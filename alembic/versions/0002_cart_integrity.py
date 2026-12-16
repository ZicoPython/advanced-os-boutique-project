"""Enforce cart uniqueness and inventory-related value checks.

Revision ID: 0002_cart_integrity
Revises: 0001_initial_schema
"""
from alembic import op

revision = "0002_cart_integrity"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None


def upgrade():
    op.create_check_constraint("ck_products_price_positive", "products", "price > 0")
    op.create_check_constraint("ck_products_inventory_nonnegative", "products", "inventory >= 0")
    op.create_unique_constraint("uq_cart_items_user_product", "cart_items", ["user_id", "product_id"])
    op.create_check_constraint("ck_cart_items_quantity_positive", "cart_items", "quantity > 0")
    op.create_check_constraint("ck_order_items_price_nonnegative", "order_items", "unit_price >= 0")
    op.create_check_constraint("ck_order_items_quantity_positive", "order_items", "quantity > 0")


def downgrade():
    op.drop_constraint("ck_order_items_quantity_positive", "order_items", type_="check")
    op.drop_constraint("ck_order_items_price_nonnegative", "order_items", type_="check")
    op.drop_constraint("ck_cart_items_quantity_positive", "cart_items", type_="check")
    op.drop_constraint("uq_cart_items_user_product", "cart_items", type_="unique")
    op.drop_constraint("ck_products_inventory_nonnegative", "products", type_="check")
    op.drop_constraint("ck_products_price_positive", "products", type_="check")
