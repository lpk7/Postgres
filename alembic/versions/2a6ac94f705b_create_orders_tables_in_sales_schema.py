"""create orders tables in sales schema

Revision ID: 2a6ac94f705b
Revises: 08f9b10355db
Create Date: 2026-07-06 16:10:49.538350

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2a6ac94f705b'
down_revision: Union[str, None] = '08f9b10355db'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with open(f"alembic/sql/{revision}_create_orders_tables_in_sales_schema/up.sql") as file:
        op.execute(file.read())


def downgrade() -> None:
    with open(f"alembic/sql/{revision}_create_orders_tables_in_sales_schema/down.sql") as file:
        op.execute(file.read())