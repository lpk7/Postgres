"""initial schema with products, categories, and warehouses

Revision ID: 08f9b10355db
Revises: 
Create Date: 2026-07-06 16:07:12.735831

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '08f9b10355db'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with open(f"alembic/sql/{revision}_initial_schema_with_products_categories_/up.sql") as file:
        op.execute(file.read())


def downgrade() -> None:
    with open(f"alembic/sql/{revision}_initial_schema_with_products_categories_/down.sql") as file:
        op.execute(file.read())