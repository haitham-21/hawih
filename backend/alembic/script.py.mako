"""%(message)s

Revision ID: %(up_revision)s
Revises: %(down_revision|comma,n)s
Create Date: %(create_date)s

"""
from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = %(repr(up_revision)s)s
down_revision: Union[str, None] = %(repr(down_revision)s)s
branch_labels: Union[str, Sequence[str], None] = %(repr(branch_labels)s)s
depends_on: Union[str, Sequence[str], None] = %(repr(depends_on)s)s


def upgrade() -> None:
    %(upgrades)s


def downgrade() -> None:
    %(downgrades)s
