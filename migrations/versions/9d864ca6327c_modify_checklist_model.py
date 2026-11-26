"""modify Checklist model

Revision ID: 9d864ca6327c
Revises: b967c6a9acc6
Create Date: 2026-11-25 21:51:14.318261

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9d864ca6327c'
down_revision: Union[str, Sequence[str], None] = 'b967c6a9acc6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None
NAMING = {'fk': 'fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s'}


def upgrade() -> None:
    with op.batch_alter_table('checklist', naming_convention=NAMING) as batch_op:
        batch_op.drop_constraint('fk_checklist_task_id_task', type_='foreignkey')
        batch_op.create_foreign_key(
            'fk_checklist_task_id_task', 'task', ['task_id'], ['id'], ondelete='CASCADE'
        )


def downgrade() -> None:
    with op.batch_alter_table('checklist', naming_convention=NAMING) as batch_op:
        batch_op.drop_constraint('fk_checklist_task_id_task', type_='foreignkey')
        batch_op.create_foreign_key(
            'fk_checklist_task_id_task', 'task', ['task_id'], ['id']
        )