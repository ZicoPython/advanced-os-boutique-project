from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from threading import Barrier
from uuid import uuid4
import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, select, text
from sqlalchemy.exc import OperationalError
from src.app.core.config import Settings, settings
from src.app.db.session import SessionLocal, engine
from src.app.main import app
from src.app.models.entities import Category, Product, User
from src.app.services.admin_bootstrap import ensure_admin


def register_and_login(client, email=None, role="admin"):
    email = email or f"{uuid4().hex}@example.com"
    response = client.post("/auth/register", json={"email": email, "password": "correct-horse-123"})
    assert response.status_code == 201
    with SessionLocal.begin() as db:
        db.scalar(select(User).where(User.email == email)).role = role
    token = client.post("/auth/login", json={"email": email, "password": "correct-horse-123"})
    assert token.status_code == 200
    return {"Authorization": f"Bearer {token.json()['access_token']}"}


def register_customer(client, email):
    return register_and_login(client, email, role="customer")


def test_health_and_openapi(client):
    assert client.get("/health").json() == {"status": "ok"}
    spec = client.get("/openapi.json").json()
    assert "/products" in spec["paths"] and "/orders" in spec["paths"]


def test_database_url_preserves_reserved_password_characters():
    candidate = Settings(
        db_host="mysql", db_port=3306, db_name="boutique", db_user="demo",
        db_password="p@ss%word", secret_key="audit-key",
    )
    rendered = candidate.database_url.render_as_string(hide_password=False)
    assert "p%40ss%25word" in rendered
    assert "p%%40ss%%25word" in candidate.alembic_url_option


def test_health_reports_database_unavailable_without_leaking_details(monkeypatch):
    def broken_db():
        class FailedSession:
            def execute(self, _statement):
                raise OperationalError("SELECT 1", {}, RuntimeError("private connection detail"))
        yield FailedSession()

    from src.app.db.session import get_db
    app.dependency_overrides[get_db] = broken_db
    try:
        with TestClient(app, raise_server_exceptions=False) as test_client:
            response = test_client.get("/health")
    finally:
        app.dependency_overrides.pop(get_db, None)
    assert response.status_code == 503
    assert "private connection detail" not in response.text


def test_catalog_crud_and_search(client):
    headers = register_and_login(client)
    category = client.post("/categories", headers=headers, json={"name": "Dresses", "description": "Everyday wear"})
    assert category.status_code == 201
    product = client.post("/products", headers=headers, json={"name": "Blue Dress", "description": "Cotton", "price": "49.90", "inventory": 8, "category_id": category.json()["id"]})
    assert product.status_code == 201
    pid = product.json()["id"]
    assert client.get("/search", params={"q": "blue"}).json()[0]["id"] == pid
    changed = client.put(f"/products/{pid}", headers=headers, json={"name": "Blue Dress", "description": "Updated", "price": "50.00", "inventory": 9, "category_id": category.json()["id"]})
    assert changed.status_code == 200 and changed.json()["inventory"] == 9
    assert client.get("/products").status_code == 200
    assert client.delete(f"/products/{pid}", headers=headers).status_code == 204
    assert client.delete(f"/categories/{category.json()['id']}", headers=headers).status_code == 204


def test_checkout_is_transactional_and_cancel_restocks(client):
    headers = register_and_login(client)
    category = client.post("/categories", headers=headers, json={"name": "Accessories"}).json()
    product = client.post("/products", headers=headers, json={"name": "Scarf", "price": "12.50", "inventory": 3, "category_id": category["id"]}).json()
    browsed = client.get("/products")
    assert browsed.status_code == 200 and any(item["id"] == product["id"] for item in browsed.json())
    assert client.post("/cart/items", headers=headers, json={"product_id": product["id"], "quantity": 2}).status_code == 201
    order = client.post("/orders", headers=headers)
    assert order.status_code == 201
    body = order.json()
    assert body["total"] == "25.00" and body["items"][0]["quantity"] == 2
    assert client.delete(f"/products/{product['id']}", headers=headers).status_code == 409
    assert client.get("/products").json()[0]["inventory"] == 1
    assert client.get("/cart", headers=headers).json() == []
    assert len(client.get("/orders", headers=headers).json()) == 1
    assert client.post("/orders", headers=headers).status_code == 400
    assert client.get("/orders").status_code == 401
    assert client.get(f"/orders/{body['id']}", headers=headers).status_code == 200
    cancelled = client.put(f"/orders/{body['id']}", headers=headers, params={"status": "cancelled"})
    assert cancelled.status_code == 200 and cancelled.json()["status"] == "cancelled"
    assert client.get("/products").json()[0]["inventory"] == 3
    assert client.delete(f"/orders/{body['id']}", headers=headers).status_code == 204
    assert client.delete(f"/products/{product['id']}", headers=headers).status_code == 204
    assert client.delete(f"/categories/{category['id']}", headers=headers).status_code == 204


def test_deleting_a_placed_order_restores_stock_once(client):
    headers = register_and_login(client)
    category = client.post("/categories", headers=headers, json={"name": "Delete order"}).json()
    product = client.post("/products", headers=headers, json={"name": "Delete me", "price": "4.00", "inventory": 2, "category_id": category["id"]}).json()
    client.post("/cart/items", headers=headers, json={"product_id": product["id"], "quantity": 1})
    order = client.post("/orders", headers=headers).json()
    assert client.get("/products").json()[0]["inventory"] == 1
    assert client.delete(f"/orders/{order['id']}", headers=headers).status_code == 204
    assert client.get("/products").json()[0]["inventory"] == 2
    assert client.delete(f"/orders/{order['id']}", headers=headers).status_code == 404


def test_auth_and_inventory_errors(client):
    assert client.post("/categories", json={"name": "No auth"}).status_code == 401
    assert client.get("/cart").status_code == 401
    assert client.post("/cart/items", json={"product_id": 1, "quantity": 1}).status_code == 401
    assert client.delete("/cart/items/1").status_code == 401
    assert client.get("/orders").status_code == 401
    assert client.post("/orders").status_code == 401
    assert client.post("/auth/register", json={"email": "not-an-email", "password": "short"}).status_code == 422
    headers = register_and_login(client, "learner@example.com")
    category = client.post("/categories", headers=headers, json={"name": "Shoes"}).json()
    product = client.post("/products", headers=headers, json={"name": "Boot", "price": "30.00", "inventory": 1, "category_id": category["id"]}).json()
    assert client.post("/cart/items", headers=headers, json={"product_id": product["id"], "quantity": 2}).status_code == 409
    assert client.post("/orders", headers=headers).status_code == 400
    assert client.post("/auth/login", json={"email": "learner@example.com", "password": "wrong-pass-123"}).status_code == 401


def test_all_catalog_crud_missing_records_duplicates_and_invalid_input(client):
    headers = register_and_login(client)
    assert client.get("/categories").status_code == 200
    category = client.post("/categories", headers=headers, json={"name": "Outerwear"})
    assert category.status_code == 201
    cid = category.json()["id"]
    assert client.get(f"/categories/{cid}").status_code == 200
    assert client.get("/categories/999999").status_code == 404
    assert client.post("/categories", headers=headers, json={"name": "Outerwear"}).status_code == 409
    other_category = client.post("/categories", headers=headers, json={"name": "Rainwear"}).json()
    assert client.put(f"/categories/{cid}", headers=headers, json={"name": "Rainwear"}).status_code == 409
    assert client.put(f"/categories/{cid}", headers=headers, json={"name": "Coats"}).status_code == 200
    assert client.put("/categories/999999", headers=headers, json={"name": "Missing"}).status_code == 404
    assert client.delete("/categories/999999", headers=headers).status_code == 404

    invalid_product = {"name": "Broken", "price": "0", "inventory": -1, "category_id": cid}
    assert client.post("/products", headers=headers, json=invalid_product).status_code == 422
    valid_product = {"name": "Jacket", "price": "79.90", "inventory": 4, "category_id": cid}
    assert client.post("/products", headers=headers, json={**valid_product, "category_id": 999999}).status_code == 404
    product = client.post("/products", headers=headers, json=valid_product)
    assert product.status_code == 201
    pid = product.json()["id"]
    assert client.get(f"/products/{pid}").status_code == 200
    assert client.get("/products/999999").status_code == 404
    assert client.get("/products").status_code == 200
    assert [p["id"] for p in client.get("/products", params={"category_id": cid}).json()] == [pid]
    assert client.get("/search", params={"q": "jacket"}).json()[0]["id"] == pid
    assert client.get("/search", params={"q": "not-there"}).json() == []
    assert client.get("/search", params={"q": ""}).status_code == 422
    assert client.put("/products/999999", headers=headers, json=valid_product).status_code == 404
    assert client.delete("/products/999999", headers=headers).status_code == 404
    assert client.delete(f"/categories/{cid}", headers=headers).status_code == 409
    updated_category = client.put(f"/categories/{cid}", headers=headers, json={"name": "Jackets"})
    assert updated_category.status_code == 200
    assert client.delete(f"/products/{pid}", headers=headers).status_code == 204
    assert client.delete(f"/categories/{cid}", headers=headers).status_code == 204
    assert client.delete(f"/categories/{other_category['id']}", headers=headers).status_code == 204


def test_password_hash_token_expiry_and_order_isolation(client):
    email = "security@example.com"
    registration = client.post("/auth/register", json={"email": email, "password": "correct-horse-123"})
    assert registration.status_code == 201
    assert "password" not in registration.text and "password_hash" not in registration.text
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == email))
        assert user is not None and user.password_hash != "correct-horse-123"
        assert user.password_hash.startswith("$argon2")
        user_id = user.id
    assert client.post("/auth/register", json={"email": email, "password": "correct-horse-123"}).status_code == 409
    token_response = client.post("/auth/login", json={"email": email, "password": "correct-horse-123"})
    assert token_response.status_code == 200
    headers = {"Authorization": f"Bearer {token_response.json()['access_token']}"}
    assert client.get("/cart", headers={"Authorization": "Bearer not-a-token"}).status_code == 401
    expired = jwt.encode({"sub": str(user_id), "exp": datetime.now(timezone.utc) - timedelta(seconds=2)}, settings.secret_key, algorithm="HS256")
    assert client.get("/cart", headers={"Authorization": f"Bearer {expired}"}).status_code == 401
    assert client.get("/orders", headers=headers).json() == []

    other_headers = register_and_login(client, "other@example.com")
    category = client.post("/categories", headers=other_headers, json={"name": "Private order test"}).json()
    product = client.post("/products", headers=other_headers, json={"name": "Hat", "price": "5.00", "inventory": 2, "category_id": category["id"]}).json()
    client.post("/cart/items", headers=headers, json={"product_id": product["id"], "quantity": 1})
    order = client.post("/orders", headers=headers).json()
    assert client.get("/orders", headers=other_headers).json() == []
    assert client.get(f"/orders/{order['id']}", headers=other_headers).status_code == 404
    assert client.get(f"/orders/{order['id']}", headers=headers).status_code == 200
    assert client.put(f"/orders/{order['id']}", headers=headers, params={"status": "shipped"}).status_code == 422
    assert client.get("/orders/999999", headers=headers).status_code == 404
    assert client.put("/orders/999999", headers=headers, params={"status": "cancelled"}).status_code == 404
    assert client.delete("/orders/999999", headers=headers).status_code == 404
    with SessionLocal.begin() as db:
        db.get(User, user_id).is_active = False
    assert client.get("/cart", headers=headers).status_code == 401


def test_customer_role_cannot_self_promote_or_manage_catalog(client):
    email = "customer-role@example.com"
    response = client.post("/auth/register", json={"email": email, "password": "fictional-test-password", "role": "admin"})
    assert response.status_code == 201
    with SessionLocal() as db:
        customer = db.scalar(select(User).where(User.email == email))
        assert customer.role == "customer"
        assert customer.password_hash != "fictional-test-password"
    token = client.post("/auth/login", json={"email": email, "password": "fictional-test-password"})
    headers = {"Authorization": f"Bearer {token.json()['access_token']}"}
    assert client.post("/categories", headers=headers, json={"name": "Denied"}).status_code == 403
    category_body = {"name": "Customer denied"}
    assert client.put("/categories/1", headers=headers, json=category_body).status_code == 403


def test_admin_bootstrap_hashes_password_and_admin_can_manage_catalog(client):
    email = "bootstrap-admin@example.com"
    password = "fictional-bootstrap-secret-for-tests"
    with SessionLocal.begin() as db:
        ensure_admin(db, email, password)
    with SessionLocal() as db:
        admin = db.scalar(select(User).where(User.email == email))
        assert admin.role == "admin" and admin.password_hash != password
        old_hash = admin.password_hash
    with SessionLocal.begin() as db:
        ensure_admin(db, email, "must-not-reset-existing-admin-password")
    with SessionLocal() as db:
        assert db.scalar(select(User).where(User.email == email)).password_hash == old_hash
    token = client.post("/auth/login", json={"email": email, "password": password})
    assert token.status_code == 200
    headers = {"Authorization": f"Bearer {token.json()['access_token']}"}
    assert client.post("/categories", headers=headers, json={"name": "Admin managed"}).status_code == 201
    assert client.get("/admin/orders", headers=headers).status_code == 200
    customer = register_customer(client, "admin-denial@example.com")
    assert client.get("/admin/orders", headers=customer).status_code == 403


def test_bootstrap_refuses_to_promote_existing_customer():
    email = "existing-customer@example.com"
    with SessionLocal.begin() as db:
        db.add(User(email=email, password_hash="already-hashed-test-fixture", role="customer"))
    with SessionLocal.begin() as db:
        with pytest.raises(RuntimeError, match="refusing promotion"):
            ensure_admin(db, email, "fictional-bootstrap-secret-for-tests")


def test_concurrent_admin_bootstrap_is_idempotent():
    email = "concurrent-admin@example.com"
    barrier = Barrier(2)

    def bootstrap():
        with SessionLocal() as db:
            barrier.wait(timeout=10)
            ensure_admin(db, email, "fictional-concurrent-bootstrap-secret")

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(bootstrap) for _ in range(2)]
        for future in futures:
            future.result(timeout=20)
    with SessionLocal() as db:
        rows = db.scalars(select(User).where(User.email == email)).all()
        assert len(rows) == 1 and rows[0].role == "admin"


def test_cart_add_remove_and_user_isolation(client):
    first_headers = register_and_login(client)
    second_headers = register_and_login(client)
    category = client.post("/categories", headers=first_headers, json={"name": "Cart test"}).json()
    product = client.post("/products", headers=first_headers, json={"name": "Bag", "price": "10.00", "inventory": 10, "category_id": category["id"]}).json()
    first = client.post("/cart/items", headers=first_headers, json={"product_id": product["id"], "quantity": 2})
    second = client.post("/cart/items", headers=first_headers, json={"product_id": product["id"], "quantity": 1})
    assert first.status_code == 201 and second.status_code == 201
    assert first.json()["id"] == second.json()["id"] and second.json()["quantity"] == 3
    assert client.get("/cart", headers=first_headers).json()[0]["quantity"] == 3
    assert client.get("/cart", headers=second_headers).json() == []
    item_id = first.json()["id"]
    assert client.delete(f"/cart/items/{item_id}", headers=second_headers).status_code == 404
    assert client.delete(f"/cart/items/{item_id}", headers=first_headers).status_code == 204
    assert client.delete(f"/cart/items/{item_id}", headers=first_headers).status_code == 404
    assert client.post("/cart/items", headers=first_headers, json={"product_id": 999999, "quantity": 1}).status_code == 404
    assert client.post("/cart/items", headers=first_headers, json={"product_id": product["id"], "quantity": 0}).status_code == 422


def test_concurrent_cart_adds_merge_into_one_line(client):
    headers = register_and_login(client)
    category = client.post("/categories", headers=headers, json={"name": "Cart race"}).json()
    product = client.post("/products", headers=headers, json={"name": "One cart line", "price": "2.00", "inventory": 5, "category_id": category["id"]}).json()
    barrier = Barrier(2)

    def add_one():
        with TestClient(app) as worker:
            barrier.wait(timeout=10)
            return worker.post("/cart/items", headers=headers, json={"product_id": product["id"], "quantity": 1})

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _unused: add_one(), range(2)))
    assert [response.status_code for response in results] == [201, 201]
    lines = client.get("/cart", headers=headers).json()
    assert len(lines) == 1 and lines[0]["quantity"] == 2


def test_concurrent_registration_keeps_unique_email(client):
    barrier = Barrier(2)
    payload = {"email": "same@example.com", "password": "correct-horse-123"}

    def register():
        with TestClient(app) as worker:
            barrier.wait(timeout=10)
            return worker.post("/auth/register", json=payload).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses = list(pool.map(lambda _unused: register(), range(2)))
    assert sorted(statuses) == [201, 409]
    with SessionLocal() as db:
        assert len(db.scalars(select(User).where(User.email == payload["email"])).all()) == 1


def test_checkout_insufficient_stock_keeps_cart_and_order_state(client):
    headers = register_and_login(client)
    category = client.post("/categories", headers=headers, json={"name": "Rollback test"}).json()
    product = client.post("/products", headers=headers, json={"name": "Limited", "price": "3.25", "inventory": 5, "category_id": category["id"]}).json()
    item = client.post("/cart/items", headers=headers, json={"product_id": product["id"], "quantity": 2}).json()
    changed = client.put(f"/products/{product['id']}", headers=headers, json={"name": "Limited", "price": "3.25", "inventory": 1, "category_id": category["id"]})
    assert changed.status_code == 200
    assert client.post("/orders", headers=headers).status_code == 409
    assert client.get("/cart", headers=headers).json()[0]["id"] == item["id"]
    assert client.get("/orders", headers=headers).json() == []
    assert client.get("/products").json()[0]["inventory"] == 1


def test_database_failure_rolls_back_new_order_inventory_and_cart(client):
    headers = register_and_login(client)
    category = client.post("/categories", headers=headers, json={"name": "DB failure"}).json()
    product = client.post("/products", headers=headers, json={"name": "Atomic", "price": "7.00", "inventory": 2, "category_id": category["id"]}).json()
    client.post("/cart/items", headers=headers, json={"product_id": product["id"], "quantity": 1})
    injected = {"value": False}

    def fail_order_item_insert(_connection, _cursor, statement, parameters, _context, _executemany):
        if statement.lstrip().lower().startswith("insert into order_items"):
            injected["value"] = True
            raise OperationalError(statement, parameters, RuntimeError("controlled audit fault"))

    event.listen(engine, "before_cursor_execute", fail_order_item_insert)
    try:
        with TestClient(app, raise_server_exceptions=False) as failing_client:
            response = failing_client.post("/orders", headers=headers)
    finally:
        event.remove(engine, "before_cursor_execute", fail_order_item_insert)
    assert injected["value"] is True and response.status_code == 500
    assert "controlled audit fault" not in response.text
    assert client.get("/orders", headers=headers).json() == []
    assert client.get("/cart", headers=headers).json()[0]["product_id"] == product["id"]
    assert client.get("/products").json()[0]["inventory"] == 2


def test_concurrent_checkouts_cannot_sell_last_unit_twice(client):
    first_headers = register_and_login(client)
    second_headers = register_and_login(client)
    category = client.post("/categories", headers=first_headers, json={"name": "Concurrent sales"}).json()
    product = client.post("/products", headers=first_headers, json={"name": "Last unit", "price": "20.00", "inventory": 1, "category_id": category["id"]}).json()
    assert client.post("/cart/items", headers=first_headers, json={"product_id": product["id"], "quantity": 1}).status_code == 201
    assert client.post("/cart/items", headers=second_headers, json={"product_id": product["id"], "quantity": 1}).status_code == 201
    barrier = Barrier(2)

    def checkout(headers):
        with TestClient(app) as worker:
            barrier.wait(timeout=10)
            return worker.post("/orders", headers=headers).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses = list(pool.map(checkout, [first_headers, second_headers]))
    assert sorted(statuses) == [201, 409]
    assert client.get("/products").json()[0]["inventory"] == 0
    assert len(client.get("/orders", headers=first_headers).json()) + len(client.get("/orders", headers=second_headers).json()) == 1


def test_concurrent_cancellation_restores_inventory_once(client):
    headers = register_and_login(client)
    category = client.post("/categories", headers=headers, json={"name": "Cancel race"}).json()
    product = client.post("/products", headers=headers, json={"name": "One sale", "price": "11.00", "inventory": 3, "category_id": category["id"]}).json()
    client.post("/cart/items", headers=headers, json={"product_id": product["id"], "quantity": 1})
    order = client.post("/orders", headers=headers).json()
    assert client.get("/products").json()[0]["inventory"] == 2
    barrier = Barrier(2)

    def cancel():
        with TestClient(app) as worker:
            barrier.wait(timeout=10)
            return worker.put(f"/orders/{order['id']}", headers=headers, params={"status": "cancelled"}).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses = list(pool.map(lambda _unused: cancel(), range(2)))
    assert sorted(statuses) == [200, 409]
    assert client.get("/products").json()[0]["inventory"] == 3


def test_mysql_check_constraints_reject_negative_inventory(client):
    headers = register_and_login(client)
    category = client.post("/categories", headers=headers, json={"name": "Constraint test"}).json()
    with pytest.raises(OperationalError, match="Check constraint"):
        with SessionLocal.begin() as db:
            db.add(Product(name="Invalid stock", price=Decimal("1.00"), inventory=-1, category_id=category["id"]))
            db.flush()
