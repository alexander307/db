"""add_role_column_to_users

Revision ID: 6eece624c129
Revises: 24b1f603c0bf
Create Date: 2026-12-05 11:07:11.875111

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '6eece624c129'
down_revision: Union[str, Sequence[str], None] = '24b1f603c0bf'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("users", sa.Column("role", sa.String(20), nullable=False, server_default="user"))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("users", "role")
