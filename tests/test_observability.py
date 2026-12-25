"""Exercise instrumentation locally with in-memory exporters."""
import json

from fastapi import FastAPI
from fastapi.testclient import TestClient
from opentelemetry.sdk._logs.export import InMemoryLogExporter
from opentelemetry.sdk.metrics.export import InMemoryMetricReader
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from sqlalchemy import create_engine, text

from src.app.core.config import settings
from src.app.observability import telemetry as module


def test_telemetry_disabled(monkeypatch):
    monkeypatch.setenv("OBSERVABILITY_ENABLED", "false")
    telemetry = module.Telemetry()
    app = FastAPI()
    app.add_middleware(module.RequestTelemetry, telemetry=telemetry)

    @app.get("/example")
    def example():
        return {"ok": True}

    assert TestClient(app).get("/example").json() == {"ok": True}
    assert not telemetry.providers
    telemetry.shutdown()


def test_request_database_and_log_correlation(monkeypatch):
    monkeypatch.setenv("OBSERVABILITY_ENABLED", "true")
    monkeypatch.setenv("OTEL_TRACES_SAMPLER_RATIO", "1")
    spans = InMemorySpanExporter()
    logs = InMemoryLogExporter()
    metrics = InMemoryMetricReader()
    monkeypatch.setattr(module, "OTLPSpanExporter", lambda **_: spans)
    monkeypatch.setattr(module, "OTLPLogExporter", lambda **_: logs)
    monkeypatch.setattr(module, "OTLPMetricExporter", lambda **_: None)
    monkeypatch.setattr(module, "PeriodicExportingMetricReader", lambda *a, **kw: metrics)
    monkeypatch.setattr(module.trace, "set_tracer_provider", lambda _: None)
    monkeypatch.setattr(module.metrics, "set_meter_provider", lambda _: None)
    logger = module.logging.getLogger("boutique.telemetry")
    previous_handlers = list(logger.handlers)
    telemetry = module.Telemetry()
    engine = create_engine(settings.database_url)
    telemetry.instrument_database(engine)
    app = FastAPI()
    app.add_middleware(module.RequestTelemetry, telemetry=telemetry)

    @app.get("/items/{item_id}")
    def item(item_id: int):
        with engine.connect() as connection:
            return {"value": connection.execute(text("SELECT 1")).scalar_one()}

    @app.get("/fail")
    def fail():
        raise RuntimeError("example failure")

    try:
        client = TestClient(app, raise_server_exceptions=False)
        assert client.get("/items/123").status_code == 200
        assert client.get("/fail").status_code == 500
        telemetry.traces.force_flush()
        telemetry.logs.force_flush()
        finished = spans.get_finished_spans()
        request = next(s for s in finished if s.name == "GET /items/{item_id}")
        database = next(s for s in finished if s.name == "mysql SELECT")
        assert database.parent.span_id == request.context.span_id
        assert "db.statement" not in database.attributes
        entries = [json.loads(record.log_record.body) for record in logs.get_finished_logs()]
        assert any(e["trace_id"] == f"{request.context.trace_id:032x}" for e in entries)
        assert any(e["status"] == 500 for e in entries)
        assert metrics.get_metrics_data() is not None
    finally:
        engine.dispose()
        telemetry.shutdown()
        for handler in list(logger.handlers):
            if handler not in previous_handlers:
                logger.removeHandler(handler)
                handler.close()
