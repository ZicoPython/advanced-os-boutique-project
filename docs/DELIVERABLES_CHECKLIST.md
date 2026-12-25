# Requirements and Deliverables Checklist

Status key: `[x]` verified complete, `[ ]` outstanding, `[~]` planned/design documented but implementation or evidence remains. No empirical evidence is marked complete until it is captured from an actual run.

## A. Assignment report

- [ ] Cover page with title, student name, student ID, CSC 505, lecturer, submission date.
- [ ] Abstract of 200-300 words reflecting actual work and measured outcomes.
- [ ] Introduction: background, objectives, relevance to Advanced OS, section organization.
- [ ] System design: architecture diagrams, technologies and configuration.
- [ ] Implementation: steps, screenshots/command outputs, used configuration and scripts.
- [ ] Results/analysis: actual performance data, tests, observations, challenges and solutions.
- [ ] Conclusion: lessons and recommendations.
- [ ] References to documentation, articles, books, tutorials and other used sources.
- [ ] Appendices: source code/GitHub link, scripts, configs and extra screenshots.

## B. Boutique API and database

- [x] FastAPI REST API with product catalog, categories, order processing, inventory and search; resource routes include GET/POST/PUT/DELETE where suitable, and `GET /search?q=`.
- [x] MySQL 8.0 runs in a separate Docker container from FastAPI; SQLAlchemy ORM, Alembic migrations and PyMySQL (`mysql+pymysql`) configured; no PostgreSQL-specific dependency/configuration.
- [x] Compose declares separate FastAPI and MySQL services, MySQL named-volume persistence and a health check; API waits on `service_healthy` (startup verified).
- [x] Safe placeholder-only `.env.example` is provided and `.gitignore` protects local `.env` files.
- [x] FastAPI reads database settings from `.env` variables and creates a `mysql+pymysql` SQLAlchemy URL without hard-coded credentials.
- [x] MySQL 8.0 integration tests cover Alembic migration, API behavior and transactional checkout; test database is a separate disposable service.
- [x] OpenAPI specification and Swagger UI; generated specification is saved as `docs/openapi.json`.
- [x] `.http` request collection prepared.
- [x] Automated API tests and coverage report (21 tests passed; 97.7% line coverage with customer/admin authorization coverage).
- [~] Swagger/OpenAPI screenshots and successful API call screenshots remain pending; schema diagram is documented in `docs/DATABASE_SCHEMA.md`; test results are in `docs/API_TEST_RESULTS.md` and Cobertura coverage in `reports/api-coverage.xml`.
- [x] Add minimal authentication and cart operations to support Login -> Browse -> Add to Cart -> Checkout; verified in MySQL-backed tests.
- [x] Customer/admin roles, environment-based administrator bootstrap, hashed admin password, admin-only catalog writes and admin order listing; verified with role-based integration tests and live admin login.

## C. OpenTelemetry, pipeline and dashboards

- [x] OTel SDK instrumentation for HTTP and database metrics and traces, with structured correlated logs.
- [x] Manual spans for Products, Categories, Orders and Search operations.
- [x] Collector pipelines route metrics to Prometheus, traces to Tempo and logs to Loki.
- [x] Grafana data sources and dashboard provisioned; all three data sources queried successfully.
- [~] Configuration files exist; real screenshots for Grafana, Prometheus, Tempo and Loki remain pending.
- [x] Demonstrated matching trace and log IDs for a sample request. See `docs/TASK2_ACCEPTANCE_REPORT.md`.

## D. Container image and registry

- [x] Multi-stage Dockerfile, non-root user, HEALTHCHECK and `.dockerignore`; runtime image built and API health verified.
- [x] Docker Compose API/MySQL and isolated test services; service health and API startup verified.
- [ ] Semantic version plus `latest` tag.
- [ ] Docker Scout scan report and findings addressed/documented before publication.
- [ ] Public Docker Hub repo, image URL, tags/history and README evidence.
- [ ] No secrets in image, repository, logs or screenshots.

## E. Linux and Windows deployments

- [ ] Linux VM: 2 vCPU, 4 GB RAM, 20 GB SSD; native Docker Engine.
- [ ] Windows VM: 2 vCPU, 4 GB RAM, 20 GB SSD; Docker Desktop + WSL2.
- [ ] Same application image, `.env` values and Compose config wherever possible.
- [ ] VM specifications, deployment scripts, successful service health evidence.
- [ ] Ablation study identifies OS/platform-specific differences and adjustments.

## F. Telemetry overhead experiments (both VMs)

- [ ] ON vs OFF instrumentation.
- [ ] Sampling 1%, 10%, 100%.
- [ ] Short vs long batch export interval (values specified in method).
- [ ] CPU, memory, p50/p95/p99 latency and throughput recorded.
- [ ] Reproducible methodology and benchmark tables/charts.
- [ ] Overhead percentage calculations for each configuration.
- [ ] Observability/performance trade-off discussion based on measured results.

## G. k6 application load tests (both VMs)

- [ ] Same k6 script and load profiles run against each VM deployment.
- [ ] Login -> Browse Products -> Add to Cart -> Checkout workflow.
- [ ] Ramping VU test, soak test >=30 minutes, spike test.
- [ ] Requests/second, latency percentiles and error rate.
- [ ] Scripts, execution logs, JSON/HTML summaries, charts and Linux-vs-Windows tables.

## H. Resource consumption (both VMs)

- [ ] CPU, memory, disk I/O and network utilization observed during stress tests.
- [ ] Monitoring time aligned to k6 load timeline.
- [ ] Prometheus dashboards and time-aligned resource graphs.
- [ ] Correlation analysis and Linux-vs-Windows comparison table.

## I. Resilience and mitigation (isolated lab only)

- [ ] Lab consists only of the Linux VM, Windows VM and self-hosted MinIO on an isolated network.
- [ ] Verify boundary/no external route before generating high-VU traffic.
- [ ] k6 high-VU tests target only fixed lab endpoints.
- [ ] Wireshark lab packet capture and traffic analysis.
- [ ] At least two defensive controls (e.g. API rate limiting and firewall rules).
- [ ] Detection logs/alerts and mitigation configuration evidence.
- [ ] Before/after latency, error rate and service availability measured.
- [ ] Incident report covers traffic characteristics, triggered defenses and measured effectiveness.
- [ ] Never direct traffic to public, third-party or external systems.

## J. Repository and evidence hygiene

- [x] Preserve the assignment PDF in repository root.
- [ ] Maintain `.env.example`; keep actual secrets out of Git.
- [ ] Keep screenshots, outputs and reports traceable to genuine runs and known test configurations.
- [ ] GitHub public repository state and link verified; publish only with explicit approval.
- [ ] Docker Hub publication and image URLs verified; publish only with explicit approval.
- [ ] Final report and artifacts reviewed against every checklist item.

## K. Environment and hardware feasibility

- [x] Exact host CPU model, core/logical processor counts, total/available RAM and C: free space recorded.
- [x] Docker Desktop client and server versions verified; Compose availability confirmed.
- [x] WSL version/default WSL2 configuration checked; no Ubuntu WSL distribution found.
- [x] VirtualBox version and host virtualization capabilities inspected; existing `mint` VM metadata read without starting or changing it.
- [x] Hardware and VM resource feasibility analysis documented in `docs/HARDWARE_FEASIBILITY.md`.
- [x] Environment setup and software installation guide prepared in `docs/ENVIRONMENT_SETUP.md`.
- [ ] Resolve the Windows guest disk size (20 GB assignment vs current 64 GB Windows 11 VM minimum) with the lecturer.
- [ ] Confirm the approved Windows guest edition and nested Docker Desktop VM platform with the lecturer.
- [ ] Confirm host with enough RAM and nested virtualization for simultaneous resilience testing, or obtain an approved alternative method.
- [ ] Obtain explicit approval before installing software, changing Windows/firmware settings, changing Docker configuration or creating VMs.

## Evidence index to fill during implementation

| Evidence ID | Evidence item | Expected location | Status |
|---|---|---|---|
| API-01 | Swagger/OpenAPI and successful API requests | `evidence/api/` | Pending |
| API-02 | Schema diagram and test/coverage report | `evidence/api/` | Pending |
| OBS-01 | Collector config and Grafana/Prometheus/Tempo/Loki screenshots | `evidence/observability/` | Pending |
| VM-01 | VM specs, health checks and deployment screenshots | `evidence/deployment/` | Pending |
| PERF-01 | k6 raw output and summaries for each profile/VM | `evidence/performance/` | Pending |
| PERF-02 | Telemetry overhead/resource graphs and calculations | `evidence/performance/` | Pending |
| RES-01 | Isolated topology, Wireshark excerpts, controls and before/after results | `evidence/resilience/` | Pending |
| PUB-01 | Docker Scout report and approved registry references | `evidence/release/` | Pending |
