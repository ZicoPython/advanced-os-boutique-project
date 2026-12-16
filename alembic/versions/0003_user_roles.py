"""Add customer/admin roles to user accounts."""
from alembic import op
import sqlalchemy as sa

revision = "0003_user_roles"
down_revision = "0002_cart_integrity"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("users", sa.Column("role", sa.String(length=16), server_default="customer", nullable=False))
    op.create_check_constraint("ck_users_role_valid", "users", "role IN ('admin', 'customer')")


def downgrade():
    op.drop_constraint("ck_users_role_valid", "users", type_="check")
    op.drop_column("users", "role")
