"""Create boutique tables.

Revision ID: 0001_initial_schema
Revises:
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("categories", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("name", sa.String(100), nullable=False), sa.Column("description", sa.Text(), nullable=True))
    op.create_index("ix_categories_name", "categories", ["name"], unique=True)
    op.create_table("products", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("name", sa.String(160), nullable=False), sa.Column("description", sa.Text(), nullable=True), sa.Column("price", sa.Numeric(10, 2), nullable=False), sa.Column("inventory", sa.Integer(), nullable=False), sa.Column("category_id", sa.Integer(), sa.ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False))
    op.create_index("ix_products_name", "products", ["name"]); op.create_index("ix_products_category_id", "products", ["category_id"])
    op.create_table("users", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("email", sa.String(254), nullable=False), sa.Column("password_hash", sa.String(255), nullable=False), sa.Column("is_active", sa.Boolean(), nullable=False), sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False))
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_table("cart_items", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False), sa.Column("product_id", sa.Integer(), sa.ForeignKey("products.id", ondelete="CASCADE"), nullable=False), sa.Column("quantity", sa.Integer(), nullable=False))
    op.create_index("ix_cart_items_user_id", "cart_items", ["user_id"]); op.create_index("ix_cart_items_product_id", "cart_items", ["product_id"])
    op.create_table("orders", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False), sa.Column("status", sa.String(24), nullable=False), sa.Column("total", sa.Numeric(10, 2), nullable=False), sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False))
    op.create_index("ix_orders_user_id", "orders", ["user_id"])
    op.create_table("order_items", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("order_id", sa.Integer(), sa.ForeignKey("orders.id", ondelete="CASCADE"), nullable=False), sa.Column("product_id", sa.Integer(), sa.ForeignKey("products.id"), nullable=False), sa.Column("product_name", sa.String(160), nullable=False), sa.Column("unit_price", sa.Numeric(10, 2), nullable=False), sa.Column("quantity", sa.Integer(), nullable=False))
    op.create_index("ix_order_items_order_id", "order_items", ["order_id"])


def downgrade():
    op.drop_table("order_items"); op.drop_index("ix_orders_user_id", table_name="orders"); op.drop_table("orders")
    op.drop_index("ix_cart_items_product_id", table_name="cart_items"); op.drop_index("ix_cart_items_user_id", table_name="cart_items"); op.drop_table("cart_items")
    op.drop_index("ix_users_email", table_name="users"); op.drop_table("users")
    op.drop_index("ix_products_category_id", table_name="products"); op.drop_index("ix_products_name", table_name="products"); op.drop_table("products")
    op.drop_index("ix_categories_name", table_name="categories"); op.drop_table("categories")
