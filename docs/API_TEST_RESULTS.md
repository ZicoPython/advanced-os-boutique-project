# API test and coverage result

This report records the actual Task 1 integration run against the isolated MySQL 8.0 test service.

| Item | Result |
|---|---|
| Command | `docker compose --profile test run --build --name boutique-acceptance-tests tests` |
| Database | Dedicated `boutique_test` MySQL 8.0 service with temporary storage |
| Migration | Alembic revision `0003_user_roles` applied successfully |
| Tests | 21 passed, 0 failed, 0 skipped |
| Total line coverage | 97.7% (418 of 428 statements covered; 10 missed) |
| Warning | One upstream Starlette/AnyIO deprecation warning from the test client |

The tests cover health and OpenAPI generation; database-unavailable health behavior; registration/login, password hashing, token expiry and protected access; customer role defaults and self-promotion denial; administrator bootstrap, password hashing, repeated/concurrent startup and refusal to promote an existing customer; admin-only catalog writes and all-order viewing; customer denial from admin routes; catalog CRUD/detail/search; cart ownership and concurrent adds; transaction-safe checkout, stock conflicts, rollback, and concurrent checkout/cancellation; and MySQL constraints. The Cobertura XML artifact is `reports/api-coverage.xml`. No performance or load-test results are included here.
