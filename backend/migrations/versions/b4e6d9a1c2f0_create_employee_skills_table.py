"""create employee skills table

Revision ID: b4e6d9a1c2f0
Revises: c8f1a7d2e963
Create Date: 2026-12-16
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "b4e6d9a1c2f0"
down_revision: Union[str, Sequence[str], None] = "c8f1a7d2e963"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "employee_skills",
        sa.Column("employee_id", sa.UUID(), nullable=False),
        sa.Column("skill_id", sa.UUID(), nullable=False),
        sa.Column("proficiency", sa.Integer(), nullable=False),
        sa.Column("years_experience", sa.Float(), nullable=True),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["employee_id"],
            ["employees.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["skill_id"],
            ["skills.id"],
            ondelete="RESTRICT",
        ),
        sa.CheckConstraint("proficiency BETWEEN 1 AND 5", name="ck_employee_skills_proficiency"),
        sa.CheckConstraint(
            "years_experience IS NULL OR years_experience >= 0",
            name="ck_employee_skills_years_experience",
        ),
        sa.PrimaryKeyConstraint("employee_id", "skill_id"),
    )
    op.create_index("ix_employee_skills_skill_id", "employee_skills", ["skill_id"])


def downgrade() -> None:
    op.drop_index("ix_employee_skills_skill_id", table_name="employee_skills")
    op.drop_table("employee_skills")
