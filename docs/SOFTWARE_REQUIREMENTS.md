# Software and Environment Requirements

## Required or planned software

| Area | Software | Purpose/status |
|---|---|---|
| Host version control | Git | Installed and available. Local commits are planned; no push without approval. |
| Host container tooling | Docker Desktop for Windows, including WSL2 backend | Docker Desktop 4.97.0 is running; client/server Engine 29.9.2 verified. Compose 5.6.1 and Scout 1.27.0 are present. WSL reports default version 2; no Ubuntu distro is installed. |
| Linux VM | Supported Linux distribution, Docker Engine, Docker Compose plugin | Required by assignment; not verified/installed in the workspace. |
| Windows VM | Windows edition supporting the required Docker Desktop + WSL2 backend; Docker Desktop | Required by assignment; VM and guest setup not verified. |
| Virtualization | Approved nested-capable platform for both guests | VirtualBox 7.2.22 is installed but reports nested hardware virtualization unavailable. Host is Windows 11 Home Single Language, so the Hyper-V role cannot be installed. VMware Workstation was not found. |
| API | Python, FastAPI, Uvicorn, SQLAlchemy, Alembic, PyMySQL | Selected ORM/migration/driver stack for MySQL 8.0; no Python runtime is registered (`py -0p` reports none), so install in a later approved stage. |
| Database | MySQL 8.0 container | Selected database; separate from the FastAPI container. Use a named data volume and health check; API startup waits for database health. |
| Tests/API examples | Pytest, coverage plugin, `.http`-capable editor/client | Required evidence; not yet created. |
| Observability | OpenTelemetry SDK/auto-instrumentation, Collector, Prometheus, Grafana, Tempo, Loki | Proposed self-hosted stack; versions/capacity to finalize during implementation. |
| Performance | k6 | Required for ramp, >=30-minute soak, spike and telemetry comparison scenarios; executable not found on PATH. |
| Resilience evidence | Wireshark | Required to analyze lab packets; Wireshark and `tshark` executables not found on PATH. |
| Object storage | Self-hosted MinIO container | Required lab target; never use a public MinIO service for resilience experiments. |
| Security scan / publication | Docker Scout, Docker Hub account; public GitHub repository | Scan and publication deliverables. Account access is not verified; do not publish until specifically approved. |

## Hardware and virtualization checks

Assignment VM specification is **2 vCPU, 4 GB RAM and 20 GB SSD per VM**. Two VMs therefore need at least 4 assigned vCPU and 8 GB guest memory before Windows host, k6 and observability overhead. Current inventory reports 8 cores/12 logical processors, 16,107 MB physical RAM, about 3.2-3.7 GB available at inspection and 301.8 GB free disk. VirtualBox reports nested hardware virtualization unavailable. Windows 11 VM minimum disk is 64 GB, so the assignment's 20 GB Windows disk target needs lecturer clarification.

Before VM setup, confirm these details on the physical machine and with the device administrator:

- Host RAM and free SSD capacity with room beyond two 20 GB virtual disks and container images/volumes.
- CPU virtualization features enabled in firmware and hypervisor compatibility.
- Windows edition/features and WSL2 availability; ability to run Docker Desktop inside the Windows VM as specified.
- Whether both VMs can run together without swapping or severe resource contention. If not, run sequential comparisons and document that limitation if the assignment permits.
- Network mode that can isolate the lab and block external routing during resilience tests.

## Accounts and access

- Student identity details for the report cover page (name and student ID).
- Docker Hub account/repository ownership and explicit approval before creating/publishing tags.
- GitHub repository is configured as `origin`; public push requires explicit approval.
- No credentials have been requested or included in this document.

## Known inspection result

The elevated read-only check verified Docker Desktop's client and server plus Compose. The restricted shell could not access the Docker named pipe. WSL is version 3.0.5, defaults to WSL2, and has no Ubuntu distribution; Docker's server reports a WSL2 kernel. VirtualBox 7.2.22 is installed, but nested hardware virtualization is unavailable in its current host configuration. Read [ENVIRONMENT_SETUP.md](ENVIRONMENT_SETUP.md) and [HARDWARE_FEASIBILITY.md](HARDWARE_FEASIBILITY.md) for details and outstanding choices.
