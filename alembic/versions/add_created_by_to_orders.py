"""add_created_by_to_orders

Revision ID: add_created_by_to_orders
Revises: grant_permissions_to_roles
Create Date: 2026-07-07 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'add_created_by_to_orders'
down_revision: Union[str, None] = 'create_auth_schema'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with open(f"alembic/sql/{revision}_add_created_by_to_orders/up.sql") as file:
        op.execute(file.read())


def downgrade() -> None:
    with open(f"alembic/sql/{revision}_add_created_by_to_orders/down.sql") as file:
        op.execute(file.read())
