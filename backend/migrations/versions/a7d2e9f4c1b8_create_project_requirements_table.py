"""create project requirements table

Revision ID: a7d2e9f4c1b8
Revises: b4e6d9a1c2f0
Create Date: 2026-12-16
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "a7d2e9f4c1b8"
down_revision: Union[str, Sequence[str], None] = "b4e6d9a1c2f0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "project_requirements",
        sa.Column("project_id", sa.UUID(), nullable=False),
        sa.Column("skill_id", sa.UUID(), nullable=False),
        sa.Column("min_proficiency", sa.Integer(), nullable=False),
        sa.Column("importance", sa.String(length=20), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["projects.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["skill_id"],
            ["skills.id"],
            ondelete="RESTRICT",
        ),
        sa.CheckConstraint(
            "min_proficiency BETWEEN 1 AND 5", name="ck_project_requirements_min_proficiency"
        ),
        sa.CheckConstraint(
            "importance IN ('required', 'preferred')", name="ck_project_requirements_importance"
        ),
        sa.PrimaryKeyConstraint("project_id", "skill_id"),
    )
    op.create_index("ix_project_requirements_skill_id", "project_requirements", ["skill_id"])


def downgrade() -> None:
    op.drop_index("ix_project_requirements_skill_id", table_name="project_requirements")
    op.drop_table("project_requirements")
