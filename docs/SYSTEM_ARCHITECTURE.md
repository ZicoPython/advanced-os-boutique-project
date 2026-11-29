# Proposed System Architecture

## Overview

The same versioned FastAPI image and Compose definition will be deployed to a Linux VM using native Docker Engine and a Windows VM using Docker Desktop with WSL2. Each deployment has a separate relational database. The k6 runner will invoke the same user workflow and profiles against each API. For resilience exercises, traffic and targets stay inside an isolated lab network containing the two VM deployments and self-hosted MinIO.

```mermaid
flowchart LR
  Client[HTTP client / .http collection] --> API[FastAPI Boutique API]
  K6[k6 runner] --> API
  API --> DB[(PostgreSQL container)]
  API -. OTLP metrics, traces, logs .-> COL[OpenTelemetry Collector]
  COL --> PROM[Prometheus]
  COL --> TEMPO[Tempo]
  COL --> LOKI[Loki]
  PROM --> GRAF[Grafana]
  TEMPO --> GRAF
  LOKI --> GRAF
  VM1[Linux VM: Docker Engine] -. same image and Compose .-> API
  VM2[Windows VM: Docker Desktop + WSL2] -. same image and Compose .-> API
  MINIO[Self-hosted MinIO in isolated lab] --- VM1
  MINIO --- VM2
```

The API and database are separate containers. The diagram shows the logical common deployment; actual service placement and whether telemetry is per-VM or centralized will be fixed after VM capacity and network constraints are confirmed. For a valid OS comparison, use identical application, data, image, configuration, traffic profile and telemetry settings wherever possible, and record unavoidable OS-specific changes.

## Application responsibilities

- **FastAPI:** versioned REST API, input validation, generated OpenAPI/Swagger UI, authentication for the demonstration workflow, product browsing/search, cart operations, checkout/order creation and inventory adjustment.
- **SQLAlchemy + PostgreSQL:** relational persistence, constraints and transactional order/inventory updates. Proposed core entities: Category, Product, User (minimal demo account), Cart, CartItem, Order, OrderItem, and Inventory (or inventory quantity on Product, finalized at schema design).
- **k6:** repeatable login -> browse products -> add to cart -> checkout flow, plus ramping, soak and spike scenarios. Destructive order creation must use prepared test data or cleanup between runs.
- **OpenTelemetry Collector:** receive OTLP signals and route them to the selected backends. Prometheus stores metrics, Tempo traces, Loki logs; Grafana links dashboards and trace-to-log context.
- **Docker Compose:** reproducible API, database, and observability services, with environment variables, health checks and persistent storage where appropriate.

## VM and test topology

```mermaid
flowchart TB
  subgraph Lab[Isolated lab network - no public/external targets]
    subgraph L[Linux VM - 2 vCPU / 4 GB / 20 GB]
      LD[Docker Engine]
      LA[API image + Compose]
      LDB[(PostgreSQL)]
      LD --> LA --> LDB
    end
    subgraph W[Windows VM - 2 vCPU / 4 GB / 20 GB]
      WD[Docker Desktop + WSL2]
      WA[Same API image + Compose]
      WDB[(PostgreSQL)]
      WD --> WA --> WDB
    end
    K[k6 runner] --> LA
    K --> WA
    M[Self-hosted MinIO] --- L
    M --- W
    FW[Lab firewall / isolation boundary] -. constrains traffic .- K
  end
```

The second diagram is a planned topology, not evidence of an existing network. Before resilience traffic, explicitly verify there is no route from the load generator to public addresses; keep targets fixed to lab addresses and capture the lab interface with Wireshark. Do not use external SaaS, public endpoints, or public IP targets for those tests.

## Security and operations

- Use `.env.example` with placeholders and a local ignored `.env`; no committed passwords or tokens.
- Run the API as a non-root user in a multi-stage image. Add a health check and narrow container port exposure.
- Keep database and MinIO credentials local and distinct; avoid real personal data.
- Pin versions for reproducibility and scan the image with Docker Scout before any publication.
- Public GitHub and Docker Hub publication are assignment deliverables but are not performed without explicit approval.

## Design decisions still to confirm

- Host capacity and VM software; whether both 4 GB VMs can run simultaneously.
- Linux distribution/version and Windows edition/build.
- Telemetry deployment placement given 4 GB per VM and observability stack resource needs.
- Exact login mechanism and test account lifecycle, rate-limit policy, firewall implementation, MinIO role, and measurement parameter values.
