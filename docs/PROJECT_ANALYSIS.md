# Project Analysis

## Assignment source and scope

The source of truth is the nine-page assignment PDF in the repository root: `Advanced Operating Systems Projects 2026 [Individual].pdf` (CSC 505 - Advanced Operating Systems, 2026/2027 Trimester One). It calls for an individual technical report and project artifacts, and explicitly requires a public GitHub repository. The local Git remote is `https://github.com/ZicoPython/advanced-os-boutique-project.git`; the current branch is `main` and planning commit `709a2ab` is preserved. The assignment PDF remains untracked. Preserve it. Remote publication still requires the student's explicit approval.

## Requirements extracted from the PDF

1. **Technical report:** cover page (project title, student name and ID, course, lecturer, submission date); 200-300 word abstract; introduction and objectives; relevance to Advanced OS; design and technology/configuration details; implementation steps with screenshots/commands/configuration; results and analysis; challenges and solutions; conclusion and recommendations; references; appendices with source/GitHub link, scripts, configs, and screenshots.
2. **Boutique REST API:** Python + FastAPI; MySQL 8.0 in a separate container; SQLAlchemy ORM, Alembic migrations and PyMySQL driver; product, category, order processing, inventory and search; GET/POST/PUT/DELETE for `/products`, `/categories`, `/orders`, and `/search?q=` as listed; complete generated OpenAPI/Swagger; repository source, OpenAPI specification, `.http` collection, coverage report; screenshots of Swagger, schema, successful API calls, unit tests and coverage.
3. **Observability:** OpenTelemetry SDK and auto-instrumentation for metrics, traces and logs; custom spans for Products, Categories, Orders and Search; flow through OTel Collector to Prometheus, Jaeger or Tempo, and Loki; Grafana dashboards and trace-to-log correlation. Capture configurations and screenshots of each backend and a correlated sample request.
4. **Container image:** multi-stage Dockerfile, non-root user, HEALTHCHECK and `.dockerignore`; Compose; semantic version (such as v1.0.0) plus `latest`; Docker Scout scan before publication; public Docker Hub repo, documentation and scan evidence.
5. **Two deployments:** identical application version on Linux and Windows VMs. Assignment specifies 2 vCPU, 4 GB RAM, 20 GB SSD each; native Docker Engine on Linux and Docker Desktop with WSL2 on Windows. Use same image, `.env` and Compose config wherever possible. Document health, VM specs, deployment scripts, differences/OS adjustments in an ablation study.
6. **Telemetry overhead:** both VMs; instrumentation on/off; sampling 1%, 10%, 100%; short/long batch export intervals. Measure CPU, memory, p50/p95/p99 latency and throughput. Include repeatable method, tables/charts and overhead percentage calculations, with trade-offs.
7. **k6 performance:** same script and load profile on both VMs; ramping VUs, soak at least 30 minutes, spike; workflow Login -> Browse Products -> Add to Cart -> Checkout. Report requests/second, latency percentiles and error rate; retain scripts, execution logs, JSON/HTML summaries and comparative charts/tables.
8. **Resource usage:** correlate CPU, memory, disk I/O and network utilization with the k6 timeline on both OSes; include time-aligned graphs, Prometheus dashboards and comparison/analysis.
9. **Resilience lab:** explicitly isolated network only, containing both VM deployments and self-hosted MinIO. Use high-VU k6, analyze lab packets with Wireshark, and implement at least two controls (examples: API rate limiting and firewall rules). Compare latency, error rate and service availability before/after; retain topology, packet excerpts, detection logs/alerts, mitigation screenshots and incident report. Never target public/third-party systems or external networks.
10. **Assessment themes:** virtualization, containerization, Advanced OS, cloud-native computing, observability, distributed monitoring, performance engineering, resource management, reliability and resilience engineering.

## Practical design decisions proposed

- Use **MySQL 8.0** as the project's single relational database, in a separate container, with SQLAlchemy, Alembic and PyMySQL (`mysql+pymysql`).
- Configure MySQL and the application with environment variables loaded from local `.env`; provide a placeholder-only `.env.example` and ignore `.env` in Git. Persist `/var/lib/mysql` in a named Compose volume, health-check MySQL, and make API startup depend on `service_healthy`.
- Keep API and database in separate containers. Add explicit login and shopping-cart operations to support the required k6 user journey; document these as supporting operations alongside the assignment's resource endpoints.
- Use **Tempo** for traces with Prometheus, Loki, Grafana and the OpenTelemetry Collector. This is a proposed cohesive self-hostable stack; confirm image/resource feasibility during implementation.
- Use a Compose project with a common API image and environment-driven settings. Keep VM-specific measurement/deployment differences documented rather than silently changing application code.
- Use reproducible k6 scenarios and save raw outputs plus machine/container resource data. Do not report performance results until the experiments have actually run.
- Conduct high-load/resilience experiments only after the isolated lab topology, routing and firewall boundaries have been verified.

## Current inspection and limits

- The planning milestone is preserved as local commit `709a2ab` on `main`; the assignment PDF remains untracked. No push or remote change occurred.
- Read-only inventory identifies a Lenovo 83GW with a 13th Gen Intel Core i5-13420H, 8 cores/12 logical processors, 16,107 MB RAM (about 3.2-3.7 GB available during the checks), and 301.8 GB free on C:. Windows is 11 Home Single Language. `systeminfo` detects an active hypervisor; VirtualBox confirms hardware virtualization, but reports nested hardware virtualization unavailable.
- WSL 3.0.5 and kernel 6.18.58.1 are installed; default WSL version is 2. WSL listed only `docker-desktop` (version 2, stopped at that snapshot), with no Ubuntu distro. Docker's responding server identified a WSL2 kernel.
- Docker Desktop 4.97.0 is running. Elevated read-only `docker version` confirmed client and server Engine 29.9.2; Compose 5.6.1 and Scout 1.27.0 are available. Normal sandbox commands were denied access to Docker's named pipe; this was a tool-session permission issue, not an engine failure.
- VirtualBox 7.2.22 is installed. One registered VM, `mint`, is powered off and configured as Ubuntu 22.10 with 8 vCPU and 11,181 MB RAM, so it does not match the assignment. VMware Workstation was not found. Windows Home cannot host the Hyper-V role used to create the assignment VMs.
- PDF text was extracted from all nine pages. Visual page rendering was unavailable because the bundled runtime lacks PyMuPDF and Poppler utilities were not present. Text extraction nevertheless exposed all page contents; visual-only details may need a later manual check.
- Task 1 contains the FastAPI/MySQL application, migrations, Docker packaging, request examples, schema guide and MySQL-backed test suite. The later credentials/admin review added migration `0003_user_roles`, admin bootstrap, and role-protected catalog and order administration. The isolated test run passed 20 tests with 97.4% line coverage (412/423 statements). The development API verified the configured admin login and `GET /admin/orders`; the admin role and Argon2 password hash were confirmed in MySQL without displaying credentials. The generated OpenAPI specification is saved under `docs/openapi.json`. No benchmark, later-stage experiment, screenshot, public image or remote change has been made. The project MySQL volume was preserved. The local `.env` remains ignored.

## Main risks and open questions

- The requested VM allocation totals 4 vCPU and 8 GB RAM before host/desktop overhead. The host had only 3.2-3.7 GB physical memory available during inspection; two-VM resilience testing risks paging and unreliable measurements.
- VirtualBox host info reports nested hardware virtualization unavailable, and the existing Windows Home host cannot manage Hyper-V VMs. A suitable nested-virtualization platform still needs to be chosen and approved.
- Assignment's 20 GB Windows VM disk conflicts with Microsoft's current 64 GB minimum for Windows 11 VMs. Current Docker Desktop documentation lists supported Windows Pro/Enterprise/Education builds, which also requires choosing the correct Windows guest edition.
- The assignment calls for both a public GitHub repository and a public Docker Hub image. Credentials and account ownership are not established; publishing is subject to explicit approval and must not expose secrets.
- Observability components, MinIO, database and API add resource load to 4 GB VMs; telemetry overhead must be measured consistently, and resource pressure must be recorded.
- Student name, student ID, due/submission date, preferred VM platform, and available virtualization host are not provided yet. Keep report fields as pending rather than guessing.
