# Boutique Web API

Beginner-friendly FastAPI example for the CSC 505 operating systems assignment. The API and MySQL 8.0 run as separate Docker Compose services. SQLAlchemy maps the tables, Alembic applies schema migrations, and PyMySQL connects to MySQL.

## Run locally with Docker Desktop

1. This workspace has a local ignored `.env` configured. On a fresh checkout, copy `.env.example` to `.env`, set distinct database passwords and a strong `SECRET_KEY`, and set a unique `ADMIN_PASSWORD` with the intended `ADMIN_EMAIL`. Keep `.env` private; Git ignores it.
2. Start the stack with `docker compose up --build`.
3. Open [Swagger UI](http://localhost:8000/docs), [ReDoc](http://localhost:8000/redoc), or inspect [OpenAPI JSON](http://localhost:8000/openapi.json). A generated snapshot is also checked in at [docs/openapi.json](docs/openapi.json).
4. Use `http/boutique.http` for sample requests. Register a user and log in to get a bearer token for protected catalog writes, cart and orders.
5. Stop the services with `docker compose stop`. MySQL data remains in the `mysql_data` named volume. To reset it, run `docker compose down` (without `-v`), confirm the volume's project label with `docker volume inspect advanced-os-boutique-project_mysql_data`, then remove only that exact volume with `docker volume rm advanced-os-boutique-project_mysql_data` after confirming its data can be discarded.

MySQL applies `MYSQL_*` credentials only when it initializes a new data volume. If you change those values after the volume has been initialized, MySQL keeps the existing database accounts. Keep the matching credentials in `.env`, or reset only the checked project database volume after confirming its data can be discarded.

Compose waits for MySQL's health check before starting the API. On API startup, Alembic applies pending migrations. The `/health` endpoint runs `SELECT 1` through the configured SQLAlchemy connection and returns 503 if MySQL is unavailable.

## Tests

The test profile starts a separate disposable MySQL 8.0 service, not the development database. It stores test database files in a temporary filesystem. The tests stop if `DB_NAME` is not exactly `boutique_test` and confirm that Alembic ran.

```powershell
docker compose --profile test run --build --rm tests
```

Coverage is printed in the test output and written as Cobertura XML to `/tmp/coverage.xml` inside the test container. The verified result and a copied coverage artifact are recorded in [docs/API_TEST_RESULTS.md](docs/API_TEST_RESULTS.md) and [reports/api-coverage.xml](reports/api-coverage.xml). Tests cover endpoint validation, authentication and ownership, catalog operations, cart isolation, database constraints, rollback, checkout stock updates, order cancellation and concurrent requests. Run them against the dedicated test service only.

## Endpoints

| Area | Routes |
|---|---|
| Health | `GET /health` |
| Accounts | `POST /auth/register`, `POST /auth/login` |
| Administration | `GET /admin/orders` (admin only) |
| Categories | `GET/POST /categories`, `GET/PUT/DELETE /categories/{id}` |
| Products | `GET/POST /products`, `GET/PUT/DELETE /products/{id}` |
| Search | `GET /search?q=...` |
| Cart | `GET /cart`, `POST /cart/items`, `DELETE /cart/items/{id}` |
| Orders | `GET/POST /orders`, `GET/PUT/DELETE /orders/{id}` |

Cart and authentication routes support the assignment's later Login -> Browse -> Add to Cart -> Checkout workflow. Customers see only their own orders. Product/category writes require an administrator bearer token; customers can browse, manage their own cart/orders, and cannot self-assign roles. The configured administrator is bootstrapped from `ADMIN_EMAIL` and `ADMIN_PASSWORD` on API startup. Admins can review all orders at `GET /admin/orders`. Order `PUT` currently supports cancellation only.

## Layout

- `src/app/api/routes/` - HTTP routes and auth dependency.
- `src/app/models/` and `src/app/schemas/` - persistence models and request/response validation.
- `src/app/core/` and `src/app/db/` - settings, password/token helpers and SQLAlchemy session.
- `alembic/` - migration environment and revisions.
- `tests/` - tests against MySQL 8.0, with isolated test DB safeguards.
- `infra/` and `docs/` - infrastructure and project documentation.

See [environment setup](docs/ENVIRONMENT_SETUP.md), [schema](docs/DATABASE_SCHEMA.md), [system architecture](docs/SYSTEM_ARCHITECTURE.md), and [deliverables checklist](docs/DELIVERABLES_CHECKLIST.md).

## Task 2 observability

Use the optional Compose override to start OpenTelemetry, Prometheus, Tempo,
Loki and Grafana. The base Compose configuration still runs without telemetry.
See the [setup and exploration guide](docs/TASK2_OBSERVABILITY_GUIDE.md) and
[verification report](docs/TASK2_ACCEPTANCE_REPORT.md). VM deployment remains
pending.
