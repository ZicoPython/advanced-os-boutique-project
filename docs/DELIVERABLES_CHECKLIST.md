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

- [ ] FastAPI REST API with product catalog, categories, order processing, inventory and search.
- [ ] GET/POST/PUT/DELETE for `/products`, `/categories`, `/orders`, and `/search?q=` as applicable to resource/search semantics.
- [ ] Separate PostgreSQL or MySQL container; schema and transaction behavior documented.
- [ ] OpenAPI specification and Swagger UI.
- [ ] `.http` request collection.
- [ ] Automated unit/API tests and coverage report.
- [ ] Swagger/OpenAPI screenshots, schema diagram, successful API results and test/coverage evidence.
- [~] Add minimal authentication and cart operations to support Login -> Browse -> Add to Cart -> Checkout; document added endpoints.

## C. OpenTelemetry, pipeline and dashboards

- [ ] OTel SDK and auto-instrumentation for metrics, traces and logs.
- [ ] Manual spans for Products, Categories, Orders and Search operations.
- [ ] Collector pipeline routes telemetry to Prometheus (metrics), Jaeger/Tempo (traces), Loki (logs).
- [ ] Grafana dashboards integrate signals and trace-to-log correlation.
- [ ] Config files and real screenshots for Grafana, Prometheus, trace backend and Loki.
- [ ] Demonstrate trace-to-log correlation for a real sample request.

## D. Container image and registry

- [ ] Multi-stage Dockerfile, non-root user, HEALTHCHECK and `.dockerignore`.
- [ ] Docker Compose files; verify service communication and health.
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
