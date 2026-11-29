# Project Analysis

## Assignment source and scope

The source of truth is the nine-page assignment PDF in the repository root: `Advanced Operating Systems Projects 2026 [Individual].pdf` (CSC 505 - Advanced Operating Systems, 2026/2027 Trimester One). It calls for an individual technical report and project artifacts, and explicitly requires a public GitHub repository. The local Git remote is `https://github.com/ZicoPython/advanced-os-boutique-project.git`; the current branch is `main`, the repository has no commits yet, and the assignment PDF is currently untracked. Preserve it. Remote publication still requires the student's explicit approval.

## Requirements extracted from the PDF

1. **Technical report:** cover page (project title, student name and ID, course, lecturer, submission date); 200-300 word abstract; introduction and objectives; relevance to Advanced OS; design and technology/configuration details; implementation steps with screenshots/commands/configuration; results and analysis; challenges and solutions; conclusion and recommendations; references; appendices with source/GitHub link, scripts, configs, and screenshots.
2. **Boutique REST API:** Python + FastAPI; PostgreSQL or MySQL in a separate container; product, category, order processing, inventory and search; GET/POST/PUT/DELETE for `/products`, `/categories`, `/orders`, and `/search?q=` as listed; complete generated OpenAPI/Swagger; repository source, OpenAPI specification, `.http` collection, coverage report; screenshots of Swagger, schema, successful API calls, unit tests and coverage.
3. **Observability:** OpenTelemetry SDK and auto-instrumentation for metrics, traces and logs; custom spans for Products, Categories, Orders and Search; flow through OTel Collector to Prometheus, Jaeger or Tempo, and Loki; Grafana dashboards and trace-to-log correlation. Capture configurations and screenshots of each backend and a correlated sample request.
4. **Container image:** multi-stage Dockerfile, non-root user, HEALTHCHECK and `.dockerignore`; Compose; semantic version (such as v1.0.0) plus `latest`; Docker Scout scan before publication; public Docker Hub repo, documentation and scan evidence.
5. **Two deployments:** identical application version on Linux and Windows VMs. Assignment specifies 2 vCPU, 4 GB RAM, 20 GB SSD each; native Docker Engine on Linux and Docker Desktop with WSL2 on Windows. Use same image, `.env` and Compose config wherever possible. Document health, VM specs, deployment scripts, differences/OS adjustments in an ablation study.
6. **Telemetry overhead:** both VMs; instrumentation on/off; sampling 1%, 10%, 100%; short/long batch export intervals. Measure CPU, memory, p50/p95/p99 latency and throughput. Include repeatable method, tables/charts and overhead percentage calculations, with trade-offs.
7. **k6 performance:** same script and load profile on both VMs; ramping VUs, soak at least 30 minutes, spike; workflow Login -> Browse Products -> Add to Cart -> Checkout. Report requests/second, latency percentiles and error rate; retain scripts, execution logs, JSON/HTML summaries and comparative charts/tables.
8. **Resource usage:** correlate CPU, memory, disk I/O and network utilization with the k6 timeline on both OSes; include time-aligned graphs, Prometheus dashboards and comparison/analysis.
9. **Resilience lab:** explicitly isolated network only, containing both VM deployments and self-hosted MinIO. Use high-VU k6, analyze lab packets with Wireshark, and implement at least two controls (examples: API rate limiting and firewall rules). Compare latency, error rate and service availability before/after; retain topology, packet excerpts, detection logs/alerts, mitigation screenshots and incident report. Never target public/third-party systems or external networks.
10. **Assessment themes:** virtualization, containerization, Advanced OS, cloud-native computing, observability, distributed monitoring, performance engineering, resource management, reliability and resilience engineering.

## Practical design decisions proposed

- Use **PostgreSQL** as the single relational database choice for the first implementation, with SQLAlchemy and migrations, to keep the project manageable and provide transactional order/inventory behavior.
- Keep API and database in separate containers. Add explicit login and shopping-cart operations to support the required k6 user journey; document these as supporting operations alongside the assignment's resource endpoints.
- Use **Tempo** for traces with Prometheus, Loki, Grafana and the OpenTelemetry Collector. This is a proposed cohesive self-hostable stack; confirm image/resource feasibility during implementation.
- Use a Compose project with a common API image and environment-driven settings. Keep VM-specific measurement/deployment differences documented rather than silently changing application code.
- Use reproducible k6 scenarios and save raw outputs plus machine/container resource data. Do not report performance results until the experiments have actually run.
- Conduct high-load/resilience experiments only after the isolated lab topology, routing and firewall boundaries have been verified.

## Current inspection and limits

- The workspace initially contained only the assignment PDF. Git reports no commits on `main`; the PDF is untracked. The remote is configured as above.
- The Docker CLI is installed (version 29.9.2) and uses the `desktop-linux` context, but the Docker Desktop engine pipe is absent, so the daemon is not currently available.
- `wsl` is present, but WSL status/list commands return `Wsl/E_ACCESSDENIED` in this inspection environment. This does not prove WSL is missing; its state could not be verified.
- Host inventory through CIM is blocked by access policy. VMware/VirtualBox command-line tools were not found. Therefore, host RAM, CPU core count, firmware virtualization support, available disk, Hyper-V status, installed Linux distributions and ability to host two VMs remain unverified. Confirm these before selecting VM software or promising both VMs can run together.
- PDF text was extracted from all nine pages. Visual page rendering was unavailable because the bundled runtime lacks PyMuPDF and Poppler utilities were not present. Text extraction nevertheless exposed all page contents; visual-only details may need a later manual check.
- No application code, benchmark, experiment, screenshot, public image, or remote change has been made.

## Main risks and open questions

- The requested VM allocation totals 4 vCPU and 8 GB RAM before host/desktop overhead; available host resources are unknown.
- Running a Windows VM with Docker Desktop/WSL2 and a Linux VM simultaneously may exceed a modest host's resources. VM software and exact image/builds must be chosen after a host capability check.
- The assignment calls for both a public GitHub repository and a public Docker Hub image. Credentials and account ownership are not established; publishing is subject to explicit approval and must not expose secrets.
- Observability components, MinIO, database and API add resource load to 4 GB VMs; telemetry overhead must be measured consistently, and resource pressure must be recorded.
- Student name, student ID, due/submission date, preferred VM platform, and available virtualization host are not provided yet. Keep report fields as pending rather than guessing.
