# Environment Assessment and Setup Guide

**Purpose:** prepare the host and VM plan for the assignment before application implementation. This document records read-only checks performed on 29 November 2026 and gives setup instructions for a later, approved infrastructure stage. No software was installed, no Windows setting was changed, and no VM was created during this assessment.

## 1. Executive assessment

The computer has a capable i5 CPU and ample disk, but only about 3.2-3.7 GB RAM was available during this check. It should handle a single 4 GB guest after reducing host memory use, but two assigned guests need 8 GB before any host, Docker, telemetry, or MinIO overhead; concurrent testing is likely to page heavily and distort performance results. Your virtualization-enabled report is consistent with `systeminfo` finding an active hypervisor and VirtualBox reporting hardware virtualization support. However, VirtualBox reports nested hardware virtualization unavailable, which blocks the required Docker Desktop inside the Windows VM unless a different platform exposes nested virtualization.

The most practical route is to use a course or lab host that can run both guests, expose nested virtualization, and meet the Windows guest edition/disk requirements. This laptop has VirtualBox 7.2.22 installed, but nested hardware virtualization is not available through its current host configuration. Windows 11 Home also cannot host the Hyper-V role/manager used to create the assignment VMs. Microsoft documents nested WSL2 in Hyper-V guests, but Docker's own VM support matrix only lists selected VDI platforms for Docker Desktop in a VM and says other hypervisors are unsupported. Ask the lecturer which environment they expect before selecting a platform. If they accept a best-effort local setup, it still needs a nested-virtualization proof-of-concept and likely more RAM.

The assignment's Windows VM specification also needs clarification: it asks for a 20 GB disk, while Microsoft's current Windows 11 VM minimum is 64 GB. A supported Windows 11 guest with Docker Desktop therefore cannot follow the 20 GB disk specification as written. Ask the course lecturer whether the Windows VM disk can be increased to at least 64 GB or whether a different supported Windows guest/build is accepted.

## 2. What was checked

| Check | Observed result | Meaning / limit |
|---|---|---|
| Git | `main` remains at `709a2ab`; the assignment PDF is untracked. The previous assessment left its guide untracked and analysis/software documents modified. | Existing commit and planning materials were preserved. This stage adds the feasibility document and updates the environment guide/checklist only; no Git add, commit, pull, or push was performed. |
| Windows edition/build | Windows 11 Home Single Language, build `26300.10075` | Hyper-V role/manager is not available on Home. Confirm the build with `winver` before selecting guest images. |
| CPU/RAM/disk | Lenovo 83GW; 13th Gen Intel Core i5-13420H; 8 cores/12 logical processors; 16,107 MB total RAM; about 3,252-3,723 MB available at check; C: has 301.8 GB free | CPU/disk are adequate. Two 4 GB guests would leave little room for Windows and the lab stack; do not run both concurrently for benchmarks without a memory plan. |
| Hardware virtualization | User reports it enabled; `systeminfo` reports a hypervisor detected and VBS running. VirtualBox host info says hardware virtualization and nested paging supported, but nested hardware virtualization unavailable. | Base virtualization is active. The current VirtualBox path does not expose the nested CPU feature required by Docker Desktop/WSL2 inside the Windows guest. WMI's false firmware flag is not decisive while a hypervisor is running. |
| Hyper-V platform | Windows Hyper-V management commands/VM service were not found; Windows edition is Home. Optional feature enumeration requires administrator elevation. | The active Microsoft hypervisor used by Windows security/WSL is not equivalent to having Hyper-V Manager available to create the assignment's VMs. |
| WSL | WSL `3.0.5`, kernel `6.18.58.1`; `wsl --status` says default version 2 and default distro `docker-desktop`; WSL1 is reported unsupported in current configuration. | WSL2 is present and configured as the default. Docker's server reports a WSL2 Linux kernel. |
| WSL distributions | `wsl --list --verbose` listed only `docker-desktop`, version 2, with state `Stopped`; no Ubuntu distribution was listed. | Ubuntu is not installed under WSL. The stopped listing is a snapshot and does not contradict the separately verified Docker server response. |
| Docker client/server | Docker Desktop 4.97.0; client and server Engine 29.9.2. Server reports Linux/amd64, Docker Desktop, WSL2 kernel, 12 CPUs and 8,183,889,920 bytes of engine-visible memory. Context is `desktop-linux`. | `docker version` and `docker info` succeeded in the elevated read-only shell. The ordinary sandbox shell gets `permission denied` on the named pipe, so its earlier error was a tool-session permission issue, not proof the engine was stopped. |
| Docker Compose | `Docker Compose version v5.6.1` | Available and responding. Docker Scout CLI 1.27.0 is also installed. |
| VirtualBox | VirtualBox 7.2.22 installed. One VM registered: `mint`, Ubuntu 22.10, powered off, 8 vCPU, 11,181 MB RAM, NAT networking. | It does not match the assignment's 2 vCPU/4 GB target. Ubuntu 22.10 reached end of life in July 2023. Do not reuse or alter this VM without approval. |
| Other software | VMware Workstation not found; Python launcher exists but `py -0p` found no Python runtime; k6 and Wireshark/tshark not found. | Install only when that approved implementation/test stage begins. |

### Why the earlier Docker check failed

The first inspection's normal shell could not access the Desktop pipe, first reporting it absent and later denied. In the current elevated read-only check, `docker version` returned both client and server sections and `docker info` reported the live Docker Desktop Linux engine. So Docker Desktop is running; the earlier failure was caused by the restricted execution session's access to the named pipe. WSL's distro listing showed the internal distro as stopped at that separate moment, while Docker's server identified its kernel as WSL2. No configuration was changed to reconcile or repair this difference.

## 3. Assignment constraints that affect the VM choice

The assignment specifies two VMs, each with 2 vCPU, 4 GB RAM and 20 GB SSD: Linux with native Docker Engine; Windows with Docker Desktop and WSL2. It also requires same-image comparisons and later an isolated lab with both VMs plus self-hosted MinIO. These assignments use 8 GB guest RAM when both are running, before Windows host and telemetry overhead.

Current requirements conflict with that Windows disk size. Microsoft lists Windows 11 VMs as requiring at least 64 GB storage, 4 GB RAM, two processors, Generation 2, Secure Boot and TPM 2.0. The stated 20 GB SSD is below the Windows 11 guest minimum. Docker Desktop's current Windows installation page lists Windows 10 Enterprise/Pro/Education 22H2 build 19045 and Windows 11 Enterprise/Pro/Education 23H2 build 22631 or later, plus WSL 2.1.5+. Verify current supported editions and servicing status when setting up; the host is reported as Home Single Language. The Windows VM should use a currently supported edition that can run Docker Desktop.

Ask the lecturer to resolve one of these before creating the Windows VM:

1. Allow at least a 64 GB virtual disk for a supported Windows 11 guest; or
2. Confirm in writing an alternative supported Windows guest and disk allocation that meets the assignment's intent.

Do not silently make a 20 GB Windows 11 VM or rely on an end-of-service Windows 10 image for a 2026 comparison. Record the approved guest edition, version and disk size in the report.

## 4. Recommended virtualization arrangement

### Platform route that best fits the nested VM requirement

Use a course-provided or other physical host capable of creating the specified Linux and Windows guests and exposing nested virtualization to the Windows guest. Microsoft's Hyper-V documentation supports WSL2 inside a nested Hyper-V VM. However, Docker's VM support page limits supported Docker Desktop VDI configurations to selected platforms and Docker Business customers; any other hypervisor is listed as unsupported. Confirm the lecturer's expected platform and acceptance of this support limitation before choosing. A Windows Pro/Enterprise/Education host with a supported nested-capable VM platform is the likely local route, but does not by itself make a Docker-unsupported VDI platform officially supported.

The present Windows 11 Home Single Language edition cannot install the Hyper-V role. Hyper-V feature state could not be fully queried without administrator access. Use a different suitable host or resolve an approved Windows edition route; do not change the edition, firmware settings, or Windows features without separate approval.

### Current host platform status

VirtualBox 7.2.22 is already installed, but `VBoxManage list hostinfo` reports nested hardware virtualization unsupported. Windows reports an active hypervisor due to its security/virtualization setup; Oracle warns VirtualBox may run more slowly when Windows Hyper-V is active. VMware Workstation is not installed. This machine has no verified local path for the Windows guest requirement at present. Do not disable security features or switch hypervisors without an approved plan.

### Run plan for resource control

- Keep the two virtual disks dynamically allocated only if the approved hypervisor supports it; reserve guest disk limits plus space for OS updates, images and telemetry data. Current C: free space is 301.8 GB.
- Start with the assignment's vCPU/RAM targets. Avoid overcommitting physical cores. With 16.1 GB total and only 3.2-3.7 GB available during inspection, running two 4 GB guests concurrently on this host would rely on paging unless substantial host memory is freed. That would distort performance measurements.
- Run ordinary k6 comparisons sequentially against Linux then Windows first, with the same script/profile, database seed, image and telemetry settings. The required resilience lab must run both VM targets together, so use a host with more RAM (32 GB recommended) or a separate lab machine to avoid severe contention.
- Keep k6 on the host or a separate runner, and put MinIO inside the isolated lab. Do not send high-load traffic to anything outside the lab.
- Include the observability stack in measurements consistently; decide whether it must be centralized or split only after capacity testing. The 4 GB VM budget may be too small for API, database and every observability service together.

## 5. Software inventory and gaps

### Already present

- Git for Windows.
- Docker Desktop 4.97.0 with client/server Engine 29.9.2, Docker Compose 5.6.1 and Docker Scout 1.27.0; client/server were verified in the elevated read-only check.
- WSL runtime 3.0.5 with kernel 6.18.58.1, default version 2. Docker reports a WSL2 server kernel. No Ubuntu distro is installed; WSL listed only the internal `docker-desktop` distro as stopped at a separate snapshot.
- VirtualBox 7.2.22; the existing powered-off `mint` VM is Ubuntu 22.10 with 8 vCPU/11,181 MB RAM and is not suitable as configured for the assignment.

### Needed later (not installed as part of this assessment)

- Hyper-V-capable host OS or a nested-virtualization proof-of-concept hypervisor; a supported Windows guest image/license; a supported Linux guest image.
- Native Docker Engine and Docker Compose plugin inside the Linux guest.
- MySQL 8.0 Docker image in a dedicated service, separate from FastAPI; use a named volume, health check and API dependency on healthy database state.
- Application database libraries for the approved API stage: SQLAlchemy, Alembic and PyMySQL. No PostgreSQL installation, driver or service is required.
- k6, Wireshark, Python, FastAPI and project dependencies during their approved stages; Docker Scout is already available.
- Docker Hub account only if/when image publication is approved; no credentials should be placed in this repository.

Command-path checks found no k6 or Wireshark/tshark executables, no VMware Workstation, and no registered Python runtime (although the Python launcher and a WindowsApps execution alias are present). VirtualBox is installed. Install Python from the official Python downloads page before the API stage; install k6 and Wireshark later for the measurement/resilience stages. Do not install a different hypervisor until the nested-virtualization route is resolved.

## 6. Setup instructions for a later approved stage

These are instructions only; they were **not run** in this assessment.

### MySQL 8.0 development database

The repository now contains a root `compose.yaml` declaring separate MySQL and FastAPI services, a persistent `mysql_data` named volume, a MySQL health check, and an API dependency on MySQL health. The API build references the planned Dockerfile, which does not exist yet. A safe `.env.example` is provided; no local `.env` or real passwords have been created. After the API stage is approved:

1. Copy `.env.example` to `.env` and replace both placeholder passwords with different local-only values. `.gitignore` excludes `.env`.
2. From the repository root, start only the database with `docker compose up -d mysql`; inspect readiness with `docker compose ps`. The MySQL service is not published on a host port; the API connects to hostname `mysql` on port `3306` through the Compose network.
3. The prepared API service already has `depends_on: mysql: condition: service_healthy`. Compose waits for the configured MySQL health check before starting it. The API service cannot be built until the FastAPI source and Dockerfile have been created.
4. Use SQLAlchemy, Alembic and PyMySQL. Construct the dialect URL with SQLAlchemy `URL.create("mysql+pymysql", ...)` from environment values instead of concatenating a credential-bearing URL string.
5. Add MySQL 8.0 integration tests for Alembic upgrades, schema constraints, transactional checkout/inventory behavior and API persistence. Point these tests at a disposable MySQL test database; do not replace database integration tests with SQLite.

The approved Task 1 now provides the FastAPI source, application configuration, Dockerfile and test suite. The local Compose runtime and isolated test profile were verified. The acceptance audit run passed 17 tests with 98.7% line coverage (379/384 statements). See `docs/API_TEST_RESULTS.md` for details.

### Step A: Verify Windows and firmware first

1. Run `winver` and confirm the actual Windows edition/version/build.
2. Open Task Manager -> Performance -> CPU and check the **Virtualization** line. Ask the device administrator to check UEFI/BIOS for Intel VT-x / Intel Virtualization Technology and VT-d, or AMD SVM, and enable the supported setting if permitted. If this session is itself a VM, ask its host administrator to expose nested virtualization.
3. Use an administrator PowerShell session to inspect optional features (read-only): `Get-WindowsOptionalFeature -Online | Where-Object FeatureName -match 'Hyper-V|VirtualMachinePlatform|Microsoft-Windows-Subsystem-Linux'`. Enabling them requires separate approval and often a restart.
4. Confirm free disk and RAM in Task Manager/Settings. Do not create guests until the 20 GB vs 64 GB Windows disk conflict is resolved.

### Step B: Repair/verify Docker Desktop on the host (if continuing to use it)

1. Start Docker Desktop from the Start menu under the same Windows user who will run the CLI, wait for its status to indicate the engine is running, then run `docker desktop status`, `wsl --list --verbose`, `docker context ls`, and `docker info`.
2. If `docker-desktop` remains stopped or the named pipe is denied, use Docker Desktop's Troubleshoot page to gather diagnostics locally. Review Docker Desktop logs and WSL status; do not upload a diagnostic bundle unless separately approved.
3. Confirm Desktop is configured for the WSL2 Linux-engine backend. Avoid reinstalling or resetting before collecting logs; those actions may remove local container data.

No command to start/stop a service or WSL subsystem was run because that changes system state and was outside this assessment.

### Step C: After the host platform and VM specification are approved

1. Install/enable only the selected hypervisor and the approved Windows virtualization features; restart if requested.
2. Download OS images only from official Microsoft and Linux distribution sources. Use a supported, licensed Windows edition. Create the Linux VM at 2 vCPU/4 GB/20 GB if approved. Create the Windows VM with lecturer-approved disk size, 2 vCPU/4 GB, Generation 2, Secure Boot and virtual TPM as required by the guest.
3. On Hyper-V, shut down the Windows guest and expose virtualization extensions from the host before its first Docker Desktop WSL2 setup. This host-level VM setting requires administrator permissions.
4. Install Docker Desktop in the Windows guest and select the WSL2 backend. Install Docker Engine and the Compose plugin in the Linux guest from Docker's official Linux instructions.
5. Configure MySQL 8.0 as a separate Compose service. Mount a named volume at `/var/lib/mysql`, add a MySQL health check, and make the API depend on `service_healthy`. Keep credentials in local `.env`; copy placeholders from `.env.example` and replace them locally.
6. Add SQLAlchemy, Alembic and PyMySQL to the API environment. Use SQLAlchemy's `mysql+pymysql` dialect and read connection parts from environment variables. Run migrations and database integration tests against a disposable MySQL 8.0 database.

## Boutique API local start and tests

The API uses Python 3.12 inside its container; no host Python installation is needed for the Docker workflow. In the project root, copy `.env.example` to `.env`, set unique local passwords and a random `SECRET_KEY`, then run:

```powershell
docker compose up --build
```

The API becomes available at `http://localhost:8000`; Swagger UI is at `/docs`. The API container runs `alembic upgrade head` before starting Uvicorn. Compose waits until MySQL 8.0 passes its health check. Persistent development records use the `mysql_data` named volume.

Run the MySQL-backed test suite in its isolated Compose profile:

```powershell
docker compose --profile test run --build --rm tests
```

That profile starts a separate MySQL 8.0 service with a temporary data filesystem; it does not connect to the development database. Tests verify the expected Alembic revision. The test fixture exits if its database name is not `boutique_test`. Keep this boundary in place when changing test configuration.

**Volume and local configuration status:** the Task 1 verification volume was checked before removal. Its Docker Compose labels matched this project, and its six application tables had zero rows; only the Alembic version row existed. A new local `.env` was then created with fresh random credentials, and clean initialization succeeded. The API and development MySQL services are currently running. Git ignores `.env`. Changing MySQL credentials after a data volume has been initialized does not change the MySQL accounts. To reset later, inspect the Compose project label and remove only its named MySQL volume after confirming its data can be discarded. Avoid broad volume-removal commands if other project volumes may contain data.
7. Install k6 and Wireshark from their official download/documentation pages only when beginning the approved measurement stage.
8. Verify the same application image/configuration on both VMs, document OS-specific differences, and capture evidence. Do not publish any image or push Git changes without separate explicit approval.

## 7. Official references and installation pages

- [Docker Desktop for Windows: requirements and installation](https://docs.docker.com/desktop/setup/install/windows-install/)
- [Docker Desktop permission requirements on Windows](https://docs.docker.com/desktop/setup/install/windows-permission-requirements)
- [Docker Desktop WSL2 backend](https://docs.docker.com/desktop/features/wsl/)
- [Microsoft: install WSL](https://learn.microsoft.com/windows/wsl/install)
- [Microsoft: run Hyper-V in a VM with nested virtualization](https://learn.microsoft.com/windows-server/virtualization/hyper-v/enable-nested-virtualization)
- [Microsoft: Windows 11 requirements for VMs](https://learn.microsoft.com/windows/whats-new/windows-11-requirements)
- [VMware/Broadcom: download and free licensing for Workstation Pro](https://knowledge.broadcom.com/external/article/368667/download-and-license-free-vmware-desktop.html)
- [VMware/Broadcom: nested virtualization support and WSL2 constraints](https://knowledge.broadcom.com/external/article?legacyId=2009916)
- [Oracle VirtualBox 7.2 user guide: VMs and nested virtualization](https://docs.oracle.com/en/virtualization/virtualbox/7.2/user/working-with-vms.html)
- [Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu/)
- [Python for Windows downloads](https://www.python.org/downloads/windows/)
- [k6 installation](https://grafana.com/docs/k6/latest/set-up/install-k6/)
- [Wireshark downloads](https://www.wireshark.org/download.html)

## 8. Decisions needed before VM creation

- Confirm `winver` result and whether virtualization flags are disabled in UEFI or masked by an outer VM.
- Confirm a supported Windows edition/license for the Windows VM.
- Ask the lecturer to approve at least 64 GB for a Windows 11 VM, or specify another supported guest/disk requirement.
- Choose a Hyper-V-capable Windows Pro/Enterprise/Education host, or approve the risk-managed VMware/VirtualBox proof-of-concept on the current host.
- Confirm whether to run both VMs sequentially for normal comparisons and simultaneously only for the isolated resilience lab.
- Approve any firmware/Windows feature changes, hypervisor installation, VM creation, Docker Desktop repair, or software installation as a separate concrete step.
