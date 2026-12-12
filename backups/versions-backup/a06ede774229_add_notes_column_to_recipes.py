"""Add notes column to recipes

Revision ID: a06ede774229
Revises: 739a4678556e
Create Date: 2026-12-05 17:03:34.539523

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'a06ede774229'
down_revision = '739a4678556e'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        'recipes',
        sa.Column('notes', sa.Text(), nullable=True)
    )

def downgrade():
    op.drop_column('recipes', 'notes')