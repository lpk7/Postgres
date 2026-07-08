"""grant_permissions_to_roles

Revision ID: grant_permissions_to_roles
Revises: create_auth_schema
Create Date: 2026-07-07 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'grant_permissions_to_roles'
down_revision: Union[str, None] = '08c9d75a4e60'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with open(f"alembic/sql/{revision}_grant_permissions_to_roles/up.sql") as file:
        op.execute(file.read())


def downgrade() -> None:
    with open(f"alembic/sql/{revision}_grant_permissions_to_roles/down.sql") as file:
        op.execute(file.read())
