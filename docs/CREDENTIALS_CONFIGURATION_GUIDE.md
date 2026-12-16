# Credentials and Authentication Configuration

This guide describes the existing configuration. It does not change application behavior or credentials. Never paste the local `.env` into a report, terminal capture, issue, or repository.

## Credential and account inventory

| Component/account | Purpose | Credential or identity | Storage / use | Environment |
|---|---|---|---|---|
| MySQL root | Database administration | Root password (`MYSQL_ROOT_PASSWORD`) | Local ignored `.env`; Compose passes it to MySQL during initialization. Not used by the API. | Development administration |
| `boutique_app` | API database access | Database password (`MYSQL_PASSWORD`) | Local ignored `.env`; Compose passes the same value to MySQL and the API's `DB_PASSWORD`. | Development service |
| Boutique customer/user | Login, cart and orders | User-selected email and password; password hash stored in `users.password_hash` | Created through `POST /auth/register`; login issues a JWT. | Application account |
| Boutique administrator | Administrative catalog and cross-customer order review | `ADMIN_EMAIL` and unique `ADMIN_PASSWORD`; password hash is stored in `users.password_hash` | Local ignored `.env`; API startup creates the admin only when absent. Existing customer accounts are never silently promoted. | Development administrator |
| JWT signer | Access-token signing and verification | `SECRET_KEY` | Local ignored `.env`, passed to API only. | Development service |
| Test MySQL account | Integration test database access | Fixed test-only values in `compose.yaml` | Passed only to the test profile; `mysql-test` stores files on temporary storage. | Tests only |
| Test API signer | Signs test access tokens | Fixed test-only `SECRET_KEY` in `compose.yaml` | Passed only to the `tests` service. | Tests only |
| Observability services | Metrics, traces, logs and dashboards | No current accounts or secrets; services are not configured yet. | Select and configure only if later components enable authentication. | Future Task 2 |
| Docker Hub | Registry login and image publication | Account login or scoped access token | Docker credential store is preferred; no registry credential is stored in this project. | Future release task, approval required |

Existing local database/JWT values are configured in `.env` and were left unchanged. A new unique bootstrap administrator password was generated and added to ignored `.env`; the administrator account is created at application startup. Test account values in `tests/test_api.py` and Compose are synthetic fixtures; test emails use reserved `example.com` addresses.

## Variables in `.env.example`

| Variable | Purpose | Required for local Compose? |
|---|---|---|
| `MYSQL_DATABASE` | Development schema name (`boutique`) | Yes |
| `MYSQL_USER` | Application database account | Yes |
| `MYSQL_PASSWORD` | Password for the application account | Yes |
| `MYSQL_ROOT_PASSWORD` | MySQL administrative account password | Yes |
| `SECRET_KEY` | Signs and verifies API JWTs | Yes |
| `ACCESS_TOKEN_MINUTES` | Token lifetime; defaults to 60 | Optional, has a default |
| `API_PORT` | Host port mapped to API container port 8000 | Optional, Compose defaults to 8000 |
| `DB_HOST` | API's database hostname; Compose service name `mysql` | Optional, Compose defaults to `mysql` |
| `DB_PORT` | MySQL port; default 3306 | Optional, Compose defaults to 3306 |

The first six variables have example entries; the first five are required by the development Compose configuration. `ACCESS_TOKEN_MINUTES`, `API_PORT`, `DB_HOST` and `DB_PORT` have defaults in Compose. `DB_NAME`, `DB_USER` and `DB_PASSWORD` are container environment variable names for the API, but the local `.env` supplies their values through `MYSQL_DATABASE`, `MYSQL_USER` and `MYSQL_PASSWORD` respectively.

## What to configure manually

For a fresh local checkout, copy `.env.example` to `.env`. Replace both database password placeholders with different, unique local passwords, and replace `SECRET_KEY` with a strong random secret. Retain the non-secret defaults unless you need another local port or database connection setting. The example currently suggests at least 32 random local characters for `SECRET_KEY`; the application does not enforce that minimum.

The current checkout has the expected development keys populated in `.env`; values were not displayed. Existing database and JWT values were not overwritten or rotated. The new admin credential is available locally in `.env`; retrieve it by opening that ignored file locally. Do not paste it into chat, reports, screenshots or Git. Do not copy it into `.env.example`.

## What Compose handles

For the development services, Compose reads `.env` automatically. It passes the MySQL schema, account and passwords to the `mysql` service, and passes the matching database name/account/password, host and port to `api`. The API uses `DB_HOST=mysql` to reach the database over the Compose network. MySQL initializes the account and schema when its data directory is first initialized. Changing `.env` later does not automatically change accounts inside an already initialized MySQL volume.

The database URL is assembled by `src/app/core/config.py` through SQLAlchemy `URL.create("mysql+pymysql", ...)`, which safely encodes reserved characters. Alembic gets the same connection settings. Do not hard-code a URL or credentials in source code.

The optional `test` profile is intentionally different: Compose supplies fixed test-only credentials and the `boutique_test` schema to the `mysql-test` and `tests` services. The test MySQL data directory uses temporary storage. The test fixture exits unless `DB_NAME` equals `boutique_test` and checks database connectivity and Alembic revision before test execution. Those test-only values are not production credentials and should never be reused for a deployed environment.

`.gitignore` excludes `.env` and `.env.*` while explicitly allowing `.env.example`. The checked-in example contains placeholders, not actual credentials.

## JWT and user passwords

`SECRET_KEY` is a server-side signing secret, not a user password. `src/app/core/security.py` signs access tokens with JWT algorithm HS256 using `settings.secret_key`; authentication verifies tokens against the configured key. `ACCESS_TOKEN_MINUTES` controls expiry. Anyone who obtains the signing key may be able to forge valid tokens, so keep it private and use a strong random value.

User passwords are hashed with `pwdlib`'s `PasswordHash.recommended()` implementation. Registration stores the resulting password hash; login verifies a submitted password against the stored hash. Plaintext passwords are not stored or returned in API responses.

## Existing source credentials

The development application gets its database credentials and JWT key from environment-backed settings. Compose contains fixed credentials only for its isolated test profile (`boutique_test`); these are deliberately test-only. The automated test suite also uses fictional passwords and `example.com` identities to exercise account flows; none are real credentials. No application user password or development database password is hard-coded into application source. Do not reuse test values outside isolated tests.

The supplied address is configured as the bootstrap administrator. The API creates it as role `admin` on startup if absent, using an Argon2 password hash. Repeated and concurrent startup is idempotent through the unique email constraint; a losing concurrent insert verifies that the winning account is an admin. If that address already belongs to a customer, startup fails safely instead of promoting the account. To rotate the admin password, change `ADMIN_PASSWORD` in ignored `.env` and perform a controlled password-hash update using an approved procedure; restarting alone deliberately does not reset an existing account's password. To disable bootstrap after initial creation, remove `ADMIN_EMAIL` and `ADMIN_PASSWORD` from local `.env`; the existing database role remains. Administrator authorization is enforced server-side for catalog writes and `GET /admin/orders`.

## Credentials for later tasks

Task 2 observability configuration may require service endpoints and, depending on selected exporters/backends, authentication tokens or passwords. The current planned local stack (OpenTelemetry Collector, Prometheus, Tempo, Loki and Grafana) is not yet configured, so no additional observability credentials are currently required. Decide which backends require authentication before adding environment variables; local unauthenticated lab endpoints may need none. Any credentials introduced later should use ignored local environment/config files and safe placeholders in examples.

Docker Hub credentials are needed only if image login or publication is approved in a later release stage. Do not store a Docker Hub password or access token in this repository or `.env`; use Docker's credential store or a narrowly scoped access token with the approved publishing workflow. Publishing is not part of this guide.

## Checklist

- [x] Local `.env` contains distinct existing MySQL application/root passwords and JWT signing key; values retained and not disclosed.
- [x] Bootstrap admin credentials are stored only in ignored local `.env`; admin role and Argon2 hash verified in the database.
- [ ] Confirm `.env` stays ignored by Git; commit only placeholder values in `.env.example`.
- [ ] Keep test-profile credentials isolated and test-only.
- [ ] Configure any observability credentials only after the backend/exporter choices are approved.
- [ ] Use a Docker credential store or scoped token for any separately approved image publication.
