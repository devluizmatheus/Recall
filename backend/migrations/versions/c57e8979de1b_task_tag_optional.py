"""task tag optional

Revision ID: c57e8979de1b
Revises: 7e06c5ea31e6
Create Date: 2026-12-10 10:47:02.898385

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c57e8979de1b'
down_revision: Union[str, Sequence[str], None] = '7e06c5ea31e6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table('task', schema=None) as batch_op:
        batch_op.alter_column('tag_id',
               existing_type=sa.INTEGER(),
               nullable=True)
        batch_op.drop_constraint('task_tag_id_fkey', type_='foreignkey')
        batch_op.create_foreign_key(
            'task_tag_id_fkey', 'tag', ['tag_id'], ['id'], ondelete='SET NULL'
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('task', schema=None) as batch_op:
        batch_op.drop_constraint('task_tag_id_fkey', type_='foreignkey')
        batch_op.create_foreign_key(
            'task_tag_id_fkey', 'tag', ['tag_id'], ['id'], ondelete='CASCADE'
        )
        batch_op.alter_column('tag_id',
               existing_type=sa.INTEGER(),
               nullable=False)