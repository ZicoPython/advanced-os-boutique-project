# Task 2 observability guide

## What the signals mean

Metrics are numbers aggregated over time, such as requests per second and
response duration. A trace follows one request through the API and its database
operations. Each timed step is a span. The trace ID identifies the whole trace
and the span ID identifies one step. Logs are individual events. The API
includes both IDs in its structured request logs so a log can be followed back
to its trace.

The API sends all three signals using OTLP to the OpenTelemetry Collector.
The Collector batches and forwards metrics to its Prometheus exporter, traces
to Tempo, and logs to Loki. Prometheus scrapes the exporter. Grafana queries
Prometheus, Tempo and Loki. No external monitoring service is needed.

## Files and configuration

- `src/app/observability/telemetry.py` implements request and database timing,
  trace context propagation, batching and structured logs.
- `compose.observability.yaml` adds the optional local monitoring services.
- `infra/observability/` contains Collector and backend configuration.
- `infra/observability/grafana/` contains provisioned data sources and dashboard.

The base Compose file leaves instrumentation off. The optional override enables
it by default. Set `OBSERVABILITY_ENABLED=false` in the local environment to
disable it even with the override. The sample environment lists the available
settings. The trace ratio ranges from 0 to 1. Batch delay and metric export
interval values are milliseconds. Queue and batch sizes control the number of
spans buffered and sent together. Lower sampling reduces trace volume and can
leave logs without a stored trace. These settings can be varied for later
approved overhead experiments.

Telemetry contains route templates, method, status, duration and trace IDs.
Database spans record operation types and timing without SQL text or parameters.
Request bodies, query strings and authorization headers are not recorded by the
instrumentation. Health probes are excluded to reduce noise.

## Start locally

Use the existing project `.env` for MySQL and API settings. Do not share it.
From the project directory, validate without printing expanded configuration.

```powershell
docker compose -f compose.yaml -f compose.observability.yaml config --quiet
docker compose -f compose.yaml -f compose.observability.yaml build api
docker compose -f compose.yaml -f compose.observability.yaml up -d --wait mysql
docker compose -f compose.yaml -f compose.observability.yaml up -d --no-deps tempo
docker compose -f compose.yaml -f compose.observability.yaml up -d --no-deps loki
docker compose -f compose.yaml -f compose.observability.yaml up -d --no-deps prometheus
docker compose -f compose.yaml -f compose.observability.yaml up -d --no-deps otel-collector
docker compose -f compose.yaml -f compose.observability.yaml up -d --no-deps grafana
docker compose -f compose.yaml -f compose.observability.yaml up -d --no-deps api
docker compose -f compose.yaml -f compose.observability.yaml ps
```

Start services incrementally and check `docker stats --no-stream`. Docker
Desktop may have less memory available than the host. Monitoring ports are
bound to loopback. Named volumes retain monitoring data and MySQL data across
restarts. Do not use `down -v` or remove volumes. To stop just the monitoring
services, use the same Compose files with `stop grafana prometheus tempo loki
otel-collector`. The API can run independently when instrumentation is disabled.

## Explore

Open [Grafana](http://localhost:3000) and find the Boutique folder and the
Boutique API observability dashboard. Generate a few normal requests to
[the API documentation](http://localhost:8000/docs), or call `/products`,
`/categories` and `/search?q=shirt`. Allow several seconds for export and
scraping. The dashboard shows request rate, 5xx rate, latency, status codes,
database latency and logs. With no traffic, rate panels may be empty.

In Explore, select Loki and query `{service_name="boutique-api"}`. Expand a
JSON log line and use its TraceID link to open the corresponding Tempo trace.
From a Tempo span, use the logs link to search related Loki entries. A trace
may be absent if sampling excluded it or export has not completed.
Prometheus is also available at [localhost:9090](http://localhost:9090).

## Troubleshooting

- If the API starts without telemetry, check the override and
  `OBSERVABILITY_ENABLED`.
- If panels are empty, generate normal traffic, wait for export and scraping,
  then check the Prometheus targets page and the selected time range.
- If traces or logs are missing, inspect the Collector and corresponding
  backend logs with `docker compose -f compose.yaml -f compose.observability.yaml
  logs --tail 50 otel-collector` and check service status.
- If a container exits, inspect that service's logs and confirm its mounted
  configuration path exists. Avoid deleting volumes to troubleshoot.
- If memory is constrained, stop unused monitoring services. A partial stack
  cannot satisfy the full three-signal acceptance check.

## Evidence checklist

Record genuine outputs for the running service list, memory usage, regression
results and coverage. Capture the dashboard after requests, a Tempo trace with
database spans, a Loki entry with matching trace ID, and the Grafana data
source checks. Record the source revision and time of each capture. Mark any
unverified item pending in the acceptance report.
