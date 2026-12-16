"""Fixtures intentionally refuse to run against the normal development DB."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from src.app.core.config import settings
from src.app.db.session import SessionLocal
from src.app.main import app


@pytest.fixture(scope="session", autouse=True)
def confirm_test_database():
    if settings.db_name != "boutique_test":
        pytest.exit("Safety stop: tests must use the dedicated boutique_test MySQL database")
    with SessionLocal() as db:
        assert db.execute(text("SELECT 1")).scalar_one() == 1
        assert db.execute(text("SELECT version_num FROM alembic_version")).scalar_one() == "0003_user_roles"


@pytest.fixture(autouse=True)
def clean_test_database():
    # Preserve the Alembic version table; remove only application rows.
    with SessionLocal.begin() as db:
        for table in ("order_items", "orders", "cart_items", "products", "categories", "users"):
            db.execute(text(f"DELETE FROM {table}"))
    yield


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
