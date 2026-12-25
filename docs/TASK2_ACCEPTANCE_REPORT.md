# Task 2 acceptance report

## Scope and baseline

Task 2 was developed on `feature/task-2-observability` from Task 1 commit
`2fa9a3d95411de74f683cbc7799db5cc30c1023c`. The Task 2 changes are uncommitted.
No push, merge, image publication, VM work or performance testing was performed.
The existing MySQL volume was retained.

## Milestone 1 — repository and branch

Git status showed the approved Task 1 baseline on `main` and two untracked
files, the assignment PDF and `docs/TASK1_PUSH_READINESS.md`. Both were
preserved. The feature branch was created with `git switch -c
feature/task-2-observability`. No service was started at this step.

## Milestone 2 — application instrumentation

Added HTTP request counters and duration histograms, SQL operation duration
and child spans, route-level spans for products, categories, search and
checkout, and structured request logs with trace and span IDs. Raw URL access
logging was disabled in the container command. The instrumentation does not
include request bodies, query strings, SQL statements or SQL parameters.
Sampling and batch settings are configurable. The base Compose file leaves
instrumentation disabled.

Files include `src/app/observability/`, the API route modules, `src/app/main.py`,
`requirements.txt`, `Dockerfile`, `.env.example` and
`tests/test_observability.py`. OpenTelemetry Python API, SDK and gRPC exporter
are pinned to 1.31.1.

## Milestone 3 — local pipeline and dashboard

Added `compose.observability.yaml` and configuration under
`infra/observability/`. Collector 0.123.0 receives OTLP over gRPC and HTTP,
limits memory and batches all three signals. Prometheus 3.2.1 scrapes the
Collector exporter. Tempo 2.7.2 receives traces and Loki 3.4.2 receives OTLP
logs. Grafana 11.6.1 provisions the three data sources and a six-panel
dashboard. Monitoring ports are bound to loopback and backends have named
volumes.

Docker Desktop was initially stopped and was started for the local deployment.
Services were started incrementally. Tempo initially rejected an incorrect
configuration field, and the API initially failed on an incorrect Python
import. Both were corrected before the successful verification. Compose
reported orphaned containers from earlier work. They were left untouched.

## Milestone 4 — live verification

The API and MySQL both reported healthy. Collector, Prometheus, Tempo, Loki
and Grafana were running. The local verification script received HTTP 200
from products, categories and search, and HTTP 404 for a missing product.
Prometheus returned HTTP and database metrics. Loki returned a structured
search log whose trace ID resolved in Tempo to a trace containing both
`search.products` and a MySQL SELECT span.

Grafana's data-source proxy returned data from Prometheus, Loki and Tempo.
The dashboard was provisioned with six panels. The Loki derived-field
expression matched a live log and the Tempo trace-to-logs data-source mapping
was present. The trace and log were matched programmatically. Clicking the
links in the Grafana browser UI was not separately verified.

Evidence is in [task2-verification.txt](../evidence/observability/task2-verification.txt).
At capture, Docker reported approximately 743 MiB across these seven
containers, with a 7.622 GiB Docker memory limit. This is a point-in-time
observation, not a performance benchmark. MySQL used the largest share.

## Milestone 5 — regression and coverage

The isolated `boutique_test` MySQL service was started, migrations ran through
`0003_user_roles`, and the complete suite ran with observability disabled.
The existing tests cover registration, login, role permissions, cart and
checkout. Two additional tests exercise disabled instrumentation and
in-memory telemetry correlation with a MySQL query.

- Passed 23, failed 0, skipped 0.
- Coverage 544 of 558 lines, or 97.49% (rounded to 97% by the terminal).
- One upstream Starlette/AnyIO deprecation warning was reported.
- [Cobertura XML](../reports/task2-coverage.xml) is the fresh coverage artifact.
- A separate disabled-mode health request returned HTTP 200.
- The test service was stopped after testing. The development database was
  not reset.

### Final commit-preparation verification

The complete suite was rerun against the isolated test database. It again
returned 23 passed, 0 failed and 0 skipped, with 544 of 558 lines covered
(97.49%) and one upstream deprecation warning. The coverage XML was refreshed.
The development connection returned `boutique` and `0003_user_roles`.
Compose validation passed, the API and MySQL were healthy, and the local
telemetry verification again found metrics, structured logs and a matching
Tempo trace with a MySQL span.

## Commands used

The following commands show the principal operations. Rebuilds and checks
were repeated after the startup corrections.

```powershell
git status --short
git branch --show-current
git log -1 --format='%H %s'
git switch -c feature/task-2-observability
docker compose -f compose.yaml -f compose.observability.yaml config --quiet
docker compose -f compose.yaml -f compose.observability.yaml --profile test --progress quiet build api tests
docker compose -f compose.yaml -f compose.observability.yaml up -d --no-recreate mysql
docker compose -f compose.yaml -f compose.observability.yaml --progress quiet up -d --no-deps --no-recreate tempo
docker compose -f compose.yaml -f compose.observability.yaml --progress quiet up -d --no-deps --no-recreate loki
docker compose -f compose.yaml -f compose.observability.yaml --progress quiet up -d --no-deps --no-recreate prometheus
docker compose -f compose.yaml -f compose.observability.yaml --progress quiet up -d --no-deps --no-recreate otel-collector
docker compose -f compose.yaml -f compose.observability.yaml --progress quiet up -d --no-deps --no-recreate grafana
docker compose -f compose.yaml -f compose.observability.yaml --progress quiet up -d --no-deps --wait api
docker compose -f compose.yaml -f compose.observability.yaml --profile test --progress quiet up -d --no-recreate --wait mysql-test
docker compose -f compose.yaml -f compose.observability.yaml --profile test --progress quiet run --name boutique-task2-regression-verified --no-deps tests
docker cp boutique-task2-regression-verified:/tmp/coverage.xml reports/task2-coverage.xml
docker compose -f compose.yaml -f compose.observability.yaml stop mysql-test
py -3.14 infra/observability/verify.py
docker compose -f compose.yaml -f compose.observability.yaml ps
docker stats --no-stream
git diff --check
```

Grafana proxy queries and its provisioned dashboard and data-source
configuration were also checked via its local HTTP API. No credentials were
included in the evidence.

## Milestone 6 — documentation and acceptance

The [setup guide](TASK2_OBSERVABILITY_GUIDE.md), README and deliverables
checklist were updated. The guide explains the architecture, configuration,
startup, exploration and troubleshooting. The verification script is
`infra/observability/verify.py`.

All three signals, matching trace and log IDs, Grafana queries, the dashboard,
the existing regression suite and disabled-mode health were verified locally.
The student reports successful Grafana access, visual inspection of Loki logs,
and a visible trace ID and Tempo link. The link destination was not separately
verified in the browser during the technical audit. No screenshot was supplied
in the available evidence directory at commit preparation. Dashboard, Tempo
trace and Loki correlation screenshots remain pending until genuine captures
are provided.
The monitoring stack remains running for local exploration. Stop it using the
guide when finished. Named volumes retain their data.

Task 2 is ready for the student's review. No commit or push has been made.
Approval is required before committing or pushing, and before starting any
later assignment stage.
