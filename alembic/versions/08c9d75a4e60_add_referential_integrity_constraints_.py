"""add referential integrity constraints for orders and order_items

Revision ID: 08c9d75a4e60
Revises: 2a6ac94f705b
Create Date: 2026-07-07 18:55:27.919843

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '08c9d75a4e60'
down_revision: Union[str, None] = '2a6ac94f705b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with open(f"alembic/sql/{revision}/up.sql") as file:
        op.execute(file.read())


def downgrade() -> None:
    with open(f"alembic/sql/{revision}/down.sql") as file:
        op.execute(file.read())