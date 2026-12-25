"""Collect bounded, payload-free telemetry for HTTP and database operations."""
import json
import logging
import os
import time
from functools import wraps

from opentelemetry import metrics, trace
from opentelemetry.exporter.otlp.proto.grpc._log_exporter import OTLPLogExporter
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator
from opentelemetry.sdk._logs import LoggerProvider, LoggingHandler
from opentelemetry.sdk._logs.export import BatchLogRecordProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.trace.sampling import ParentBased, TraceIdRatioBased
from opentelemetry.trace import Status, StatusCode
from sqlalchemy import event


def operation_span(name):
    """Name a business operation without recording its arguments."""
    def decorate(function):
        @wraps(function)
        def wrapped(*args, **kwargs):
            with trace.get_tracer("boutique.operations").start_as_current_span(
                name, record_exception=False, set_status_on_exception=False
            ):
                return function(*args, **kwargs)
        return wrapped
    return decorate


class Telemetry:
    def __init__(self):
        self.enabled = os.getenv("OBSERVABILITY_ENABLED", "false").lower() == "true"
        self.providers = []
        self.logger = logging.getLogger("boutique.telemetry")
        self.logger.setLevel(logging.INFO)
        self.logger.propagate = False
        if not self.enabled:
            return

        ratio = float(os.getenv("OTEL_TRACES_SAMPLER_RATIO", "1"))
        if not 0 <= ratio <= 1:
            raise ValueError("OTEL_TRACES_SAMPLER_RATIO must be between 0 and 1")
        endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://otel-collector:4317")
        resource = Resource.create({"service.name": "boutique-api", "deployment.environment.name": "local"})
        self.traces = TracerProvider(resource=resource, sampler=ParentBased(TraceIdRatioBased(ratio)))
        self.traces.add_span_processor(BatchSpanProcessor(
            OTLPSpanExporter(endpoint=endpoint, insecure=True),
            schedule_delay_millis=int(os.getenv("OTEL_BSP_SCHEDULE_DELAY", "5000")),
            max_export_batch_size=int(os.getenv("OTEL_BSP_MAX_EXPORT_BATCH_SIZE", "256")),
            max_queue_size=int(os.getenv("OTEL_BSP_MAX_QUEUE_SIZE", "1024")),
        ))
        self.meters = MeterProvider(resource=resource, metric_readers=[
            PeriodicExportingMetricReader(
                OTLPMetricExporter(endpoint=endpoint, insecure=True),
                export_interval_millis=int(os.getenv("OTEL_METRIC_EXPORT_INTERVAL", "5000")),
            )
        ])
        self.logs = LoggerProvider(resource=resource)
        self.logs.add_log_record_processor(BatchLogRecordProcessor(
            OTLPLogExporter(endpoint=endpoint, insecure=True),
            schedule_delay_millis=int(os.getenv("OTEL_BLRP_SCHEDULE_DELAY", "5000")),
        ))
        trace.set_tracer_provider(self.traces)
        metrics.set_meter_provider(self.meters)
        self.logger.addHandler(LoggingHandler(logger_provider=self.logs))
        console = logging.StreamHandler()
        console.setFormatter(logging.Formatter("%(message)s"))
        self.logger.addHandler(console)
        self.tracer = self.traces.get_tracer("boutique")
        meter = self.meters.get_meter("boutique")
        self.requests = meter.create_counter("boutique.http.requests", unit="1")
        self.duration = meter.create_histogram("boutique.http.request.duration", unit="s")
        self.db_duration = meter.create_histogram("boutique.db.operation.duration", unit="s")
        self.providers = [self.traces, self.meters, self.logs]

    def instrument_database(self, engine):
        if not self.enabled:
            return

        # Capture operation type and elapsed time, never SQL text or parameters.
        @event.listens_for(engine, "before_cursor_execute")
        def before(_conn, _cursor, statement, _parameters, context, _many):
            verb = statement.lstrip().split(None, 1)[0].upper() if statement.strip() else "OTHER"
            verb = verb if verb in {"SELECT", "INSERT", "UPDATE", "DELETE", "BEGIN", "COMMIT", "ROLLBACK"} else "OTHER"
            context.boutique_started = time.monotonic()
            context.boutique_verb = verb
            context.boutique_span = self.tracer.start_span(
                f"mysql {verb}", attributes={"db.system": "mysql", "db.operation.name": verb}
            )

        def finish(context, failed=False):
            if context is None or not hasattr(context, "boutique_span"):
                return
            span = context.boutique_span
            if failed:
                span.set_status(Status(StatusCode.ERROR))
            span.end()
            self.db_duration.record(time.monotonic() - context.boutique_started,
                                    {"db.operation.name": context.boutique_verb})
            del context.boutique_span

        @event.listens_for(engine, "after_cursor_execute")
        def after(_conn, _cursor, _statement, _parameters, context, _many):
            finish(context)

        @event.listens_for(engine, "handle_error")
        def error(context):
            finish(context.execution_context, failed=True)

    def shutdown(self):
        for provider in self.providers:
            provider.shutdown()


class RequestTelemetry:
    """ASGI middleware using route templates instead of raw URLs."""
    def __init__(self, app, telemetry):
        self.app = app
        self.telemetry = telemetry

    async def __call__(self, scope, receive, send):
        t = self.telemetry
        if not t.enabled or scope["type"] != "http" or scope["path"] == "/health":
            return await self.app(scope, receive, send)
        headers = {k.decode("latin1"): v.decode("latin1") for k, v in scope["headers"]}
        parent = TraceContextTextMapPropagator().extract(headers)
        started = time.monotonic()
        status = 500
        method = scope["method"] if scope["method"] in {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"} else "OTHER"

        async def capture(message):
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            await send(message)

        with t.tracer.start_as_current_span("HTTP request", context=parent, kind=trace.SpanKind.SERVER,
                                            record_exception=False, set_status_on_exception=False) as span:
            try:
                await self.app(scope, receive, capture)
            finally:
                route = getattr(scope.get("route"), "path", "unmatched")
                attrs = {"http.request.method": method, "http.route": route, "http.response.status_code": status}
                span.update_name(f"{method} {route}")
                span.set_attributes(attrs)
                if status >= 500:
                    span.set_status(Status(StatusCode.ERROR))
                t.requests.add(1, attrs)
                elapsed = time.monotonic() - started
                t.duration.record(elapsed, attrs)
                ctx = span.get_span_context()
                t.logger.info(json.dumps({
                    "event": "http.request", "method": method, "route": route, "status": status,
                    "duration_seconds": round(elapsed, 6), "trace_id": f"{ctx.trace_id:032x}",
                    "span_id": f"{ctx.span_id:016x}",
                }))
