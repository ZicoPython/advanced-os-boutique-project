# Implementation Roadmap

Work proceeds stage by stage. Planning and host assessment are complete. The student approved Task 1 (Boutique Web API), covering API/database implementation, local Compose packaging and MySQL-backed automated tests. Later VM, observability, measurement, resilience and publication stages still require approval. Any push or publication always needs explicit approval.

## Stage 0 - Assignment analysis and project setup (complete)

- Extract all assignment and report requirements.
- Establish permanent repository instructions and project directories.
- Create requirements, architecture, roadmap, and evidence checklist.
- Confirm host/VM feasibility before selecting VM software.
- Exit: planning documents reviewed by student; open facts recorded.

## Stage 1 - Confirm host and finalize design (environment assessed; open VM risks remain)

- Check host CPU/RAM/disk, firmware virtualization, Windows edition/features, WSL2, Docker Desktop engine and VM software access.
- Choose the Linux distribution/build and Windows VM build; verify the assigned 2 vCPU/4 GB/20 GB allocation is feasible.
- Freeze endpoint semantics, login/cart design, schema, Compose service set, telemetry signal routing and lab isolation plan.
- Exit: API/database design is documented. VM host feasibility remains limited; see hardware assessment.

## Stage 2 - Boutique Web API (Task 1 complete)

- Build modular FastAPI application with MySQL 8.0 in its own container, SQLAlchemy ORM, Alembic migrations, PyMySQL (`mysql+pymysql`), validation and safe environment-based configuration.
- Use the prepared `.env.example` and `.gitignore` protection for `.env`; extend the prepared root Compose MySQL service with the API service and `depends_on: condition: service_healthy` when the API container exists.
- Implement catalog, categories, search, orders and inventory; add minimal authentication/cart operations required by the k6 workflow.
- Generate OpenAPI and `.http` examples; write unit/API tests and coverage output.
- Add unit and integration tests for MySQL 8.0, migration upgrades, transactional order/inventory behavior, database-dependent API behavior and persistent data across container restarts; use a disposable MySQL test database.
- Exit: documented locally repeatable API/MySQL startup, passing MySQL-backed tests, coverage output, schema and migration evidence.

## Stage 3 - Container packaging and local Compose (Task 1 local packaging complete)

- Add multi-stage non-root API image, health check and `.dockerignore`; integrate it with the existing MySQL 8.0 Compose service.
- Confirm container networking, named-volume database persistence, API startup ordering on MySQL health, and health checks.
- Run Docker Scout and review findings before a proposed publication; publication itself remains approval-gated.
- Exit: reproducible local stack and verified service health. Image scan remains before any future publication.

## Stage 4 - Observability (approval needed)

- Add OpenTelemetry SDK/auto-instrumentation and manual spans for required operations.
- Configure Collector, Prometheus, Tempo, Loki and Grafana; add dashboards and trace/log correlation.
- Capture actual telemetry evidence and resource baseline.
- Exit: end-to-end telemetry demonstrated for a sample API request.

## Stage 5 - VM deployments and isolation (approval needed)

- Deploy identical image/configuration to Linux Docker Engine and Windows Docker Desktop/WSL2 VMs.
- Record actual VM specifications and OS-specific adjustments.
- Build an isolated network containing both VM services and self-hosted MinIO; verify boundaries and routing before load.
- Exit: both deployments pass health checks, isolation is evidenced, and configuration differences are documented.

## Stage 6 - Measurement instrumentation and methodology (approval needed)

- Define repeat counts, warm-up, duration, concurrency, sampling and short/long export interval values.
- Add host/container monitoring for CPU, memory, disk I/O and network with timestamps aligned to k6.
- Validate that telemetry ON/OFF conditions differ only as intended.
- Exit: dry-run methodology and data capture validated; no guessed results.

## Stage 7 - k6 performance and overhead experiments (approval needed)

- Run same ramping, >=30-minute soak, spike and shopping workflow against each deployment.
- Measure telemetry ON/OFF and 1%, 10%, 100% sampling with short/long batch intervals.
- Preserve raw JSON, logs, summaries, environment metadata and resource time series; compute percentiles, throughput, overhead and comparative charts.
- Exit: complete reproducible result set and analysis with limitations.

## Stage 8 - Controlled resilience experiments (approval needed)

- Only after isolated-lab verification: test the two VM APIs and self-hosted MinIO with controlled k6 traffic.
- Implement and evaluate at least two defenses, such as API rate limiting and lab firewall rules; capture Wireshark traffic and detection evidence.
- Compare measured latency, error rate and availability before/after controls; stop if traffic could leave the lab.
- Exit: incident report backed by genuine evidence and a verified lab boundary.

## Stage 9 - Report, evidence review and submission package (approval needed)

- Write the report using the required structure and actual results only; include references, diagrams, screenshots and appendices.
- Verify checklist completion, reproducibility, secrets hygiene and public repository readiness.
- Prepare Git commits at milestones; request approval before pushing or publishing Docker Hub artifacts.
- Exit: student-reviewed submission package with any limitations clearly stated.
