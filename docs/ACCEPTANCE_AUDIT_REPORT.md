# Independent Acceptance Audit — Boutique Web API Task 1

**Audit date:** 29 November 2026
**Scope:** Independent code, documentation and local-runtime review of Task 1 only. Later assignment stages were intentionally excluded.

## 1. Executive finding

**Task 1 is acceptable for a local academic API demonstration, with limitations and evidence still outstanding.** The implementation uses FastAPI, MySQL 8.0, SQLAlchemy, Alembic and PyMySQL. The API and database run as separate Compose services; MySQL persistence uses the existing project named volume. The API waits for MySQL health, applies migrations at startup, and exposes a database-aware health endpoint. The API container runs as a non-root user.

The isolated MySQL integration run completed with **17 passed, 0 failed** and **98.7% line coverage (379/384 statements)**. One upstream Starlette/AnyIO deprecation warning was reported. The local API health endpoint returned `{"status":"ok"}` and Alembic reported `0002_cart_integrity (head)`. An explicit persistence check survived a MySQL restart in this audit workflow; the temporary marker was removed and a follow-up query found zero marker rows. The project volume was not deleted.

This does not mean the overall assignment is complete. Swagger/API screenshots and other evidence are pending; there are no observability services, VM deployments, k6 or performance results, resilience lab results, Docker Scout report, or published image/repository in this Task 1 audit. Do not use these results as production-readiness approval.

## 2. Sources and review method

- Cross-checked requirements in `Advanced Operating Systems Projects 2026 [Individual].pdf` and its existing text extraction in `docs/PROJECT_ANALYSIS.md`.
- Inspected application routes, schemas, models, configuration, migrations, Dockerfile, Compose configuration, test fixtures, request collection, README and database documentation.
- Ran the full suite in the dedicated `boutique_test` MySQL 8.0 service using temporary storage. The fixture refuses to run unless the configured database name is exactly `boutique_test` and checks the Alembic head revision.
- Inspected the active Compose services, API health, current migration revision, project volume name and application data counts.
- Did not push to GitHub, publish an image, delete the persistent project volume, create VMs, or run later-stage experiments.

The PDF was checked using the repository's existing extracted text because PDF command-line inspection/rendering tools were unavailable in the current environment. The source assignment PDF was preserved.

## 3. Requirement acceptance matrix

| Requirement | Status | Audit evidence |
|---|---|---|
| FastAPI boutique API and OpenAPI | **PASS** | Live `/health` and `/openapi.json` tests; generated OpenAPI snapshot at `docs/openapi.json`. |
| MySQL 8.0 separate from API; SQLAlchemy/Alembic/PyMySQL | **PASS** | Compose defines separate services; integration fixture verifies MySQL-backed migration head `0002_cart_integrity`. |
| Catalog, category, search and order functions | **PASS** | CRUD, detail, filtering, search, checkout, order retrieval, cancellation and deletion tested. |
| Login, cart and checkout user journey | **PASS** | Registration/login, browse, cart, checkout, order and stock effects exercised end-to-end against test MySQL. |
| Persistent database and startup health ordering | **PASS** | Existing named volume `advanced-os-boutique-project_mysql_data`; MySQL health check; API depends on healthy MySQL. Restart persistence check passed. |
| Automated integration tests and coverage | **PASS** | 17 passed; 98.7% line coverage; Cobertura file `reports/api-coverage.xml`. |
| Assignment screenshots and final report | **PARTIAL** | API screenshot evidence remains pending; final course report remains a later deliverable. |
| OpenTelemetry, dashboards and trace/log correlation | **NOT IN SCOPE / PENDING** | Task 1 audit did not implement or test these later-stage requirements. |
| Linux/Windows VM deployments and comparison | **NOT IN SCOPE / PENDING** | No VM was created or changed. Host feasibility constraints remain in `docs/HARDWARE_FEASIBILITY.md`. |
| k6, telemetry overhead and resource measurements | **NOT IN SCOPE / PENDING** | No benchmark or load test was run. |
| Isolated resilience lab and mitigations | **NOT IN SCOPE / PENDING** | No high-load or resilience activity was run. |
| Docker Scout scan and public image | **NOT IN SCOPE / PENDING** | No scan or publication was performed in this audit. |

## 4. Endpoint verification

All listed success and error statuses below are asserted in `tests/test_api.py` against the isolated MySQL test database. Tests also verify that protected routes reject missing or invalid authentication and that user-owned cart/order data is isolated.

| Endpoint(s) | Verified behavior and representative status |
|---|---|
| `GET /health` | `200` with DB available; simulated DB failure returns generic `503` without leaking connection details. |
| `GET /openapi.json` | `200`; expected paths are present. |
| `POST /auth/register` | `201`; invalid input `422`; duplicate email `409`; concurrent duplicate registration resolves to one `201` and one `409`. |
| `POST /auth/login` | `200`; wrong password `401`. |
| `GET /categories`, `POST /categories`, `GET/PUT/DELETE /categories/{id}` | Listing/detail/create/update/delete success; missing `404`; duplicate name `409`; referenced-category deletion `409`; mutations require authentication. |
| `GET /products`, `POST /products`, `GET/PUT/DELETE /products/{id}` | Listing/filter/detail/create/update/delete success; invalid body `422`; missing product/category `404`; missing IDs `404`; product referenced by order cannot be deleted (`409`). Mutations require authentication. |
| `GET /search?q=` | Matching and empty result success; empty query `422`. |
| `GET /cart`, `POST /cart/items`, `DELETE /cart/items/{item_id}` | Auth required (`401` otherwise); add/list/remove success; invalid quantity `422`; unavailable quantity `409`; missing or another user's line `404`; concurrent adds merge into one line. |
| `POST /orders`, `GET /orders`, `GET /orders/{id}`, `PUT /orders/{id}?status=cancelled`, `DELETE /orders/{id}` | Checkout and retrieval success; empty cart `400`; insufficient stock `409`; invalid status `422`; missing or another user's order `404`; cancel/delete restore stock once under concurrent requests. |

## 5. Business logic and data integrity

- Checkout checks stock and locks cart/product rows, decrements inventory, snapshots line item values, creates the order and clears the cart in one transaction.
- A controlled database fault during order-item creation returns a generic server failure and leaves no order; the cart and inventory remain unchanged.
- Concurrent checkout for a single remaining unit produces one successful order and one conflict; inventory does not become negative.
- Cancelling or deleting a placed order restores stock; row locking prevents concurrent cancellation from restoring stock twice.
- A unique `(user_id, product_id)` cart constraint and serialized cart updates prevent duplicate cart lines during concurrent additions.
- Database constraints enforce positive prices and quantities and nonnegative stock. MySQL constraint behavior was tested directly.
- Registration stores Argon2 password hashes; response payloads omit passwords and hashes. JWT tests cover invalid/expired tokens and inactive users.
- Alembic migration `0002_cart_integrity` is the current head. A percent-escaped Alembic URL option handles reserved characters in database passwords.

## 6. Security and known limitations

Positive findings: local `.env` is ignored by Git, `.env.example` contains placeholders, API credentials are passed through environment variables, tests use a distinct database and test-only credentials, health/error responses avoid exposing database details, and the runtime container uses UID 10001 (`appuser`).

Limitations to address before treating the service as more than an academic demonstration:

- Catalog write operations are available to any authenticated account; there is no administrator role or role-based catalog authorization.
- There is no registration/login rate limiting, email verification, logout/revocation mechanism, or password reset flow.
- Secret strength is configured by the operator; the application does not enforce a minimum entropy policy. Keep a strong random secret in local `.env` and rotate it through an approved process.
- No external security review, dependency vulnerability scan, or Docker Scout result is part of this audit.

## 7. Runtime, persistence and test results

The live Compose snapshot showed API and MySQL both healthy. The API ran as `appuser`. MySQL remained on the `mysql:8.0` image. `alembic current` returned `0002_cart_integrity (head)`, and the live health request returned `{"status":"ok"}`.

The exact named volume observed was `advanced-os-boutique-project_mysql_data`. It is the active Compose project's persistent database volume and was **preserved**. A separate audit marker was inserted, the MySQL service was restarted, and the marker was verified after restart; the marker was then deleted. A read-only follow-up showed `acceptance_marker_categories=0`; all six application table counts were zero. The isolated tests ran against a separate temporary filesystem and did not use this persistent volume.

Final isolated suite result: `17 passed, 1 warning in 3.84s`; coverage was 379/384 statements, 98.7%. The warning is an upstream `DeprecationWarning` for Starlette's test-client use of the AnyIO `BlockingPortal` alias. The XML report is saved at `reports/api-coverage.xml`.

## 8. Commands executed and results

Commands below are shown without secrets. The Docker CLI commands were run in an approved elevated shell because the ordinary workspace shell could not access Docker Desktop's named pipe.

| Command | Result |
|---|---|
| `docker compose --profile test run --build --name boutique-acceptance-tests tests` | Exit 0; 17 passed, 0 failed; coverage 379/384 (98.7%); one deprecation warning. Test MySQL uses temporary storage. |
| `docker compose ps` | API and MySQL reported healthy; the test MySQL service was healthy before it was stopped at the end. |
| `docker volume ls --format '{{.Name}}'` | Listed `advanced-os-boutique-project_mysql_data`; it was retained. |
| `docker inspect --format '{{.Config.User}}' advanced-os-boutique-project-api-1` | `appuser`. |
| `docker compose up --build -d` | Exit 0; API image rebuilt and API container recreated; existing MySQL service/volume retained. MySQL became healthy before API startup. Compose warned that the named test-runner container was an orphan; it was removed explicitly after collecting coverage. |
| `docker compose exec -T api alembic current` | `0002_cart_integrity (head)`. |
| `docker compose exec -T api python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/health').read().decode())"` | `{"status":"ok"}`. |
| Read-only SQLAlchemy query for `acceptance-%` categories and application table counts | Marker count 0; categories, products, users, cart items, orders and order items each had 0 rows. |
| `docker cp boutique-acceptance-tests:/tmp/coverage.xml reports/api-coverage.xml` | Coverage XML copied to the repository report path. |
| `docker rm boutique-acceptance-tests` | Removed only the completed test runner container; did not remove a volume. |
| `docker compose --profile test stop mysql-test` | Stopped only the temporary test database service. Development API and MySQL remain running. |

An initial attempt to run the marker query had PowerShell quoting trouble and did not execute the SQL. It made no data changes. The corrected read-only SQLAlchemy query above then succeeded and confirmed zero marker rows.

## 9. Documentation and repository state

The API test results and checklist now reflect the 17-test, 98.7% coverage run. The coverage artifact is available at `reports/api-coverage.xml`. The assignment PDF, planning documents and planning commit `709a2ab` were preserved. No commit, push or image publication occurred. The worktree contains existing Task 1 implementation/planning changes; this audit did not commit them.

## 10. Recommendation and next approvals

Accept Task 1 for local academic demonstration, subject to review of this report and the remaining screenshot evidence. Before continuing, review the current application/documentation changes and decide whether to approve the next assignment stage. Separate approval and lecturer decisions are still needed before installing missing software, changing host/VM configuration, creating VMs, running later-stage load/resilience experiments, scanning/publishing images, or pushing to GitHub. In particular, resolve the Windows guest edition and disk-size conflict in `docs/HARDWARE_FEASIBILITY.md` before VM creation.

No next-stage work is started by this report. Work is stopped here for user review.
