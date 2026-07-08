"""create_auth_schema

Revision ID: create_auth_schema
Revises: 2a6ac94f705b
Create Date: 2026-07-07 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'create_auth_schema'
down_revision: Union[str, None] = 'grant_permissions_to_roles'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with open(f"alembic/sql/{revision}_create_auth_schema/up.sql") as file:
        op.execute(file.read())


def downgrade() -> None:
    with open(f"alembic/sql/{revision}_create_auth_schema/down.sql") as file:
        op.execute(file.read())
