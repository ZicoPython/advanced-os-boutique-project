# Software and Environment Requirements

## Required or planned software

| Area | Software | Purpose/status |
|---|---|---|
| Host version control | Git | Installed and available. Local commits are planned; no push without approval. |
| Host container tooling | Docker Desktop for Windows, including WSL2 backend | Docker CLI 29.9.2 is present, but its engine is not running/available in this inspection. WSL is present but its status could not be read due access denial. |
| Linux VM | Supported Linux distribution, Docker Engine, Docker Compose plugin | Required by assignment; not verified/installed in the workspace. |
| Windows VM | Windows edition supporting the required Docker Desktop + WSL2 backend; Docker Desktop | Required by assignment; VM and guest setup not verified. |
| Virtualization | Hyper-V, VMware Workstation, or VirtualBox (choose after compatibility/capacity check) | No VMware/VirtualBox CLI was found. Hypervisor and firmware virtualization status could not be queried. |
| API | Python, FastAPI, Uvicorn, SQLAlchemy, PostgreSQL driver and migration tool (proposed Alembic) | Implement in a later approved stage; not installed as project dependencies yet. |
| Database | PostgreSQL container | Proposed database choice; separate from the API container. |
| Tests/API examples | Pytest, coverage plugin, `.http`-capable editor/client | Required evidence; not yet created. |
| Observability | OpenTelemetry SDK/auto-instrumentation, Collector, Prometheus, Grafana, Tempo, Loki | Proposed self-hosted stack; versions/capacity to finalize during implementation. |
| Performance | k6 | Required for ramp, >=30-minute soak, spike and telemetry comparison scenarios; not verified installed. |
| Resilience evidence | Wireshark | Required to analyze lab packets; not verified installed. |
| Object storage | Self-hosted MinIO container | Required lab target; never use a public MinIO service for resilience experiments. |
| Security scan / publication | Docker Scout, Docker Hub account; public GitHub repository | Scan and publication deliverables. Account access is not verified; do not publish until specifically approved. |

## Hardware and virtualization checks

Assignment VM specification is **2 vCPU, 4 GB RAM and 20 GB SSD per VM**. Two VMs therefore need at least 4 assigned vCPU and 8 GB guest memory in total, in addition to Windows host, Docker Desktop/WSL2, k6 and observability overhead. This is only the sum of guest allocations, not a claim that a host with exactly those resources is sufficient.

The current environment prevented querying physical RAM, CPU count, free disk, firmware virtualization, Hyper-V and VM inventory. Before VM setup, check:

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

The host exposes Docker CLI and WSL commands, but Docker Engine access failed because the Docker Desktop Linux engine pipe was not found. WSL commands returned `Wsl/E_ACCESSDENIED`, and Windows CIM inventory was denied by the environment. These are inspection limitations; they do not establish whether the host itself lacks the underlying features. Re-check interactively before selecting the VM plan.
