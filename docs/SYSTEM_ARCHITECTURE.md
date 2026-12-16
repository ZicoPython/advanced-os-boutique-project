# Proposed System Architecture

## Overview

The same versioned FastAPI image and Compose definition will be deployed to a Linux VM using native Docker Engine and a Windows VM using Docker Desktop with WSL2. Each deployment has a separate relational database. The k6 runner will invoke the same user workflow and profiles against each API. For resilience exercises, traffic and targets stay inside an isolated lab network containing the two VM deployments and self-hosted MinIO.

```mermaid
flowchart LR
  Client[HTTP client / .http collection] --> API[FastAPI Boutique API]
  K6[k6 runner] --> API
  API --> DB[(MySQL 8.0 container)]
  DB -. service_healthy gates API startup .-> API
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

The API and database are separate containers. The root `compose.yaml` declares both services, maps application settings into the API, and makes the API depend on MySQL with `condition: service_healthy`. The API runs Alembic migrations before Uvicorn starts. A separate opt-in test profile has an isolated, temporary MySQL database. The diagram shows the target logical deployment; actual VM placement and telemetry topology belong to later stages.

## Application responsibilities

- **FastAPI:** versioned REST API, input validation, generated OpenAPI/Swagger UI, authentication for the demonstration workflow, product browsing/search, cart operations, checkout/order creation and inventory adjustment.
- **SQLAlchemy + MySQL 8.0:** relational persistence, constraints and transactional order/inventory updates. Use Alembic for schema migrations and PyMySQL through SQLAlchemy's `mysql+pymysql` dialect. Core entities: Category, Product, User, CartItem, Order and OrderItem; current stock is stored on Product.
- Build the connection with SQLAlchemy `URL.create("mysql+pymysql", ...)` from `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `DB_HOST` and `DB_PORT` settings, supplied by Compose from the MySQL variables in local `.env`. This safely handles URL-reserved characters without committing a connection URL.
- **k6:** repeatable login -> browse products -> add to cart -> checkout flow, plus ramping, soak and spike scenarios. Destructive order creation must use prepared test data or cleanup between runs.
- **OpenTelemetry Collector:** receive OTLP signals and route them to the selected backends. Prometheus stores metrics, Tempo traces, Loki logs; Grafana links dashboards and trace-to-log context.
- **Docker Compose:** API and MySQL run in separate services. Store MySQL data in the `mysql_data` named volume mounted at `/var/lib/mysql`; MySQL has a `mysqladmin ping` health check and the API depends on `service_healthy`. Local settings come from `.env`; only placeholders are provided in `.env.example`.

## VM and test topology

```mermaid
flowchart TB
  subgraph Lab[Isolated lab network - no public/external targets]
    subgraph L[Linux VM - 2 vCPU / 4 GB / 20 GB]
      LD[Docker Engine]
      LA[API image + Compose]
      LDB[(MySQL 8.0)]
      LD --> LA --> LDB
    end
    subgraph W[Windows VM - 2 vCPU / 4 GB / 20 GB]
      WD[Docker Desktop + WSL2]
      WA[Same API image + Compose]
      WDB[(MySQL 8.0)]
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
- Use only the MySQL 8.0 image and PyMySQL/SQLAlchemy configuration; do not add PostgreSQL drivers, images, service names or dialect URLs.
- Run the API as a non-root user in a multi-stage image. Add a health check and narrow container port exposure.
- Keep database and MinIO credentials local and distinct; avoid real personal data.
- Pin versions for reproducibility and scan the image with Docker Scout before any publication.
- Public GitHub and Docker Hub publication are assignment deliverables but are not performed without explicit approval.

## Design decisions still to confirm

- Host capacity and VM software; whether both 4 GB VMs can run simultaneously.
- Linux distribution/version and Windows edition/build.
- Telemetry deployment placement given 4 GB per VM and observability stack resource needs.
- Exact login mechanism and test account lifecycle, rate-limit policy, firewall implementation, MinIO role, and measurement parameter values.
