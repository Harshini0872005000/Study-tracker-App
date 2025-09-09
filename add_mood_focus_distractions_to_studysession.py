""add mood focus_distractions to studysession

Revision ID: 5a2b3c4d5e6f
Revises: 190c800ddb03
Create Date: 2025-09-04 02:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '5a2b3c4d5e6f'
down_revision = '190c800ddb03'
branch_labels = None
depends_on = None

def upgrade():
    # Add new columns to study_session table
    op.add_column('study_session', sa.Column('mood', sa.String(length=20), nullable=True))
    op.add_column('study_session', sa.Column('focus_level', sa.Integer(), nullable=True))
    op.add_column('study_session', sa.Column('distractions', sa.Integer(), server_default='0', nullable=False))
    
    # Add index for better query performance on date field
    op.create_index(op.f('ix_study_session_date'), 'study_session', ['date'], unique=False)


def downgrade():
    # Drop the index first
    op.drop_index(op.f('ix_study_session_date'), table_name='study_session')
    
    # Drop the columns
    op.drop_column('study_session', 'distractions')
    op.drop_column('study_session', 'focus_level')
    op.drop_column('study_session', 'mood')
