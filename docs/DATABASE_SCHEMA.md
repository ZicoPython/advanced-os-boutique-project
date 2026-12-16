# Boutique API database schema

The application stores data in MySQL 8.0. SQLAlchemy models live under `src/app/models/`; Alembic revisions `0001_initial_schema`, `0002_cart_integrity`, and `0003_user_roles` create the tables and add integrity constraints and customer/admin roles. Existing users receive the `customer` role by migration default. Product prices and order totals use fixed-precision `DECIMAL(10,2)` values. MySQL checks require valid roles, positive product prices and nonnegative inventory; cart lines are unique per user/product with positive quantities.

```mermaid
erDiagram
  CATEGORIES ||--o{ PRODUCTS : classifies
  USERS ||--o{ CART_ITEMS : owns
  PRODUCTS ||--o{ CART_ITEMS : selected
  USERS ||--o{ ORDERS : places
  ORDERS ||--|{ ORDER_ITEMS : contains
  PRODUCTS ||--o{ ORDER_ITEMS : purchased
  CATEGORIES { int id PK; string name UK; text description }
  PRODUCTS { int id PK; string name; decimal price; int inventory; int category_id FK }
  USERS { int id PK; string email UK; string password_hash; string role; bool is_active }
  CART_ITEMS { int id PK; int user_id FK; int product_id FK; int quantity }
  ORDERS { int id PK; int user_id FK; string status; decimal total; datetime created_at }
  ORDER_ITEMS { int id PK; int order_id FK; int product_id FK; string product_name; decimal unit_price; int quantity }
```

Orders retain the product name and unit price as purchase-time snapshots. Checkout locks the selected cart and product rows, checks stock, decrements inventory, creates the order and clears the cart inside one transaction. Cancelling or deleting a placed order restores stock; order-row locks prevent duplicate restoration during concurrent cancellation/deletion. Integration tests use an isolated temporary MySQL test service and verify that Alembic applied the expected head revision.
