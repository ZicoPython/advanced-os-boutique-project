# Hardware and Virtualization Feasibility

**Assessment date:** 29 November 2026
**Scope:** read-only assessment for the assignment's Linux and Windows VM deployments. No software/settings/VMs were changed.

## Executive assessment

The processor and disk are adequate for the assigned VM sizes. The main limits are memory and nested virtualization. The computer has 16.1 GB RAM, but only about 3.2-3.7 GB was available during inspection. Two assignment-sized guests require 8 GB RAM together before host and service overhead. The current VirtualBox installation reports that nested hardware virtualization is unavailable, so it cannot currently provide the feature required for Docker Desktop/WSL2 inside the Windows guest. Windows 11 Home cannot host the Hyper-V role, and Docker documents only a limited set of supported Docker Desktop-in-VM environments.

**Current result:** suitable for preparing or running one lightweight VM at a time after reducing memory pressure; **not a verified platform for the complete two-VM assignment**. The simultaneous resilience lab is likely to page heavily on this 16 GB computer. A 32 GB host and a nested-virtualization environment confirmed by the lecturer are recommended for that stage.

## Measured host facts

| Item | Read-only result | Feasibility |
|---|---|---|
| Manufacturer/model | Lenovo 83GW | Laptop model recorded; upgradeability not assessed. |
| Processor | 13th Gen Intel Core i5-13420H | Adequate processor family for virtualization. |
| Cores / logical processors | 8 cores / 12 logical processors | The two target guests need 4 vCPU total. CPU allocation is plausible, though k6 adds host load. |
| Physical memory | 16,107 MB (about 16.1 GB / 15.7 GiB) | Meets basic single-VM use, but leaves little overhead for two simultaneous guests and telemetry. |
| Available physical memory during check | 3,252 MB from VirtualBox host info; 3,723 MB from `systeminfo` (measurements occurred at different times) | Current free headroom is low. Close memory-heavy programs before even a single 4 GB guest; avoid simultaneous benchmark VMs on this host. |
| C: free space | 301.8 GB | Sufficient for guest disks and images, subject to the Windows VM's 64 GB minimum disk requirement and project data growth. |
| Windows host | Windows 11 Home Single Language, build 26300.10075 | Hyper-V role/manager is not available on Home. Confirm supported guest edition and build before provisioning. |
| Hardware virtualization | User reports enabled; `systeminfo` says a hypervisor is detected. VirtualBox reports hardware virtualization and nested paging support. | Base hardware virtualization is active. |
| Nested virtualization | VirtualBox reports `Processor supports nested HW virtualization: no`. | Current VirtualBox path does not expose the required nested CPU feature to run WSL2/Docker Desktop inside a guest. |
| Security hypervisor | `systeminfo` reports virtualization-based security running, with Hypervisor-Enforced Code Integrity | Explains why WMI's firmware/SLAT booleans did not agree with the user report; the WMI values are not decisive while the host hypervisor is active. Do not disable security features to change VM behavior without a reviewed plan. |

Memory comparison: when both VMs are assigned the required 4 GB, 8 GB is allocated to guests. That leaves about 8.1 GB of physical RAM for the Windows host, virtualization software and monitoring even before application/telemetry use. At inspection, the host already had only 3.2-3.7 GB available. The ordinary performance comparisons should be run sequentially. The resilience task requires both targets in one isolated lab, so a larger host is strongly recommended to avoid paging that would contaminate results.

## Docker and WSL checks

| Component | Result |
|---|---|
| Docker Desktop | 4.97.0, running and responding in the elevated read-only check |
| Docker client/server | Client 29.9.2 and Docker Desktop server Engine 29.9.2 both returned in `docker version` |
| Docker server platform | Linux/amd64; kernel `6.18.58.1-microsoft-standard-WSL2`; server reports 12 CPUs and 8,183,889,920 bytes of engine-visible memory |
| Docker context | `desktop-linux`, endpoint `npipe:////./pipe/dockerDesktopLinuxEngine` |
| Docker Compose | v5.6.1, version command successful |
| WSL | WSL 3.0.5, kernel 6.18.58.1; default version is 2 and default distro is `docker-desktop` |
| WSL distributions | Listing returned only `docker-desktop` (version 2, state Stopped at that snapshot). No Ubuntu distro is installed. The Docker server simultaneously reported a live WSL2 kernel, so the distro-state snapshot should not be treated as proof that Docker is down. |

The ordinary sandbox shell receives `permission denied` when it accesses Docker's named pipe and WSL's distro list. Re-running read-only checks with elevated access returned a complete Docker client/server response and the WSL status. Thus the earlier Docker CLI error was a permission boundary in the inspection shell, not a failed Docker installation. No Docker configuration was changed.

## Virtualization platform inventory

### Oracle VirtualBox

- Installed version: 7.2.22.
- VirtualBox host info reports 12 logical processors, 8 cores, about 16,107 MB RAM, hardware virtualization supported, nested paging supported, and nested hardware virtualization **not supported/available** in this configuration.
- One existing VM is registered: `mint`, type Ubuntu 22.10 (64-bit), powered off, 8 vCPU, 11,181 MB RAM, NAT networking. It does not match the assignment's 2 vCPU/4 GB specification and Ubuntu 22.10 reached end of life on 20 July 2023. It was inspected only; it was not started, edited, or deleted.
- VirtualBox is therefore the only detected general-purpose VM manager, but the nested feature needed for a Windows guest running Docker Desktop is unavailable in the current configuration.

### Hyper-V

- Windows reports a Microsoft hypervisor is active, which is used by Windows security/virtualization features and WSL2.
- The host is Windows 11 Home Single Language. Microsoft says the Hyper-V role cannot be installed on Windows Home. The Hyper-V management cmdlets/service were not available in this inspection. The active hypervisor does not mean this edition can create and manage the assignment's Hyper-V VMs.

### VMware Workstation

- No VMware Workstation executable was found at its standard install path; it is not currently available.
- Installing it would not by itself solve the nested Docker Desktop requirement. VMware/Broadcom documents constraints when Hyper-V is active on the Workstation host.

## Assignment fit and constraints

1. **Linux VM:** 2 vCPU, 4 GB RAM, 20 GB disk with native Docker Engine is feasible on this laptop one at a time if memory is freed and the OS image is current. The existing `mint` VM is oversized and uses Ubuntu 22.10, so it should not be used as-is.
2. **Windows VM:** 2 vCPU and 4 GB are possible as guest allocations, but Docker Desktop with WSL2 requires nested virtualization. VirtualBox host info currently says nested hardware virtualization is unavailable. Hyper-V VM management cannot be used from this Windows Home host.
3. **Windows guest disk:** assignment says 20 GB; Microsoft's current Windows 11 VM requirement is 64 GB or more. This needs lecturer approval or an approved alternative guest specification.
4. **Windows guest edition:** Docker's current Windows installation guide lists Pro, Enterprise or Education editions and supported builds. Use a supported, licensed Windows guest, not an unverified Home guest.
5. **Docker Desktop in a VM:** Docker's current VDI support page limits supported nested Docker Desktop environments to Docker Business customers using VMware ESXi, Azure VM or supported Nutanix VDI; it lists other hypervisors as unsupported. The assignment's local Hyper-V/VirtualBox approach may work technically with nested virtualization, but would be outside Docker's documented support matrix. Confirm the course's expected setup and acceptable evidence.
6. **Memory and resilience:** both guests plus MinIO and observability services would leave too little predictable RAM on this laptop at current use. A 32 GB host (or another lab computer) is recommended for simultaneous resilience experiments; if unavailable, discuss a documented sequential or otherwise instructor-approved method. Do not change the required test scope silently.

## Recommended route

1. Ask the lecturer which virtualization platform is expected for a Windows VM that runs Docker Desktop/WSL2 and how to handle the 20 GB vs 64 GB disk mismatch.
2. Prefer a course lab host/desktop with at least 32 GB RAM, a supported Windows Pro/Enterprise/Education host or an approved VDI provider, and nested virtualization confirmed before setup.
3. If the lecturer approves this laptop, use its existing VirtualBox only as a best-effort proof-of-concept after obtaining approval for a disposable Windows guest and any required host feature settings. First confirm nested virtualization can be presented to the guest; the present VirtualBox host report says it cannot. Do not modify or reuse the existing `mint` VM without separate approval.
4. Run Linux-vs-Windows performance tests one VM at a time on this laptop if feasible. Reserve simultaneous two-VM operation for the resilience test only on a host with sufficient memory and verified isolation.

## Official references

- [Docker Desktop Windows requirements](https://docs.docker.com/desktop/setup/install/windows-install/)
- [Docker Desktop in VM/VDI environments](https://docs.docker.com/desktop/setup/vm-vdi/)
- [Microsoft: Hyper-V installation and Windows edition requirements](https://learn.microsoft.com/windows-server/virtualization/hyper-v/get-started/Install-Hyper-V)
- [Microsoft: nested virtualization and WSL2](https://learn.microsoft.com/windows-server/virtualization/hyper-v/enable-nested-virtualization)
- [Microsoft: Windows 11 VM requirements](https://learn.microsoft.com/windows/whats-new/windows-11-requirements)
- [Oracle VirtualBox 7.2: nested virtualization and Windows Hyper-V interaction](https://docs.oracle.com/en/virtualization/virtualbox/7.2/user/working-with-vms.html)
- [Ubuntu release list and end-of-life dates](https://ubuntu.com/project/docs/release-team/list-of-releases/)
