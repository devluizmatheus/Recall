from datetime import date, datetime
from enum import Enum

from sqlalchemy import DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import (
    Mapped,
    mapped_as_dataclass,
    mapped_column,
    registry,
    relationship,
)

from .models_mixin import ActiveMixin, TimestampMixin

table_registry = registry()


@mapped_as_dataclass(table_registry, kw_only=True)
class User(TimestampMixin, ActiveMixin):
    __tablename__ = 'user'

    id: Mapped[int] = mapped_column(init=False, primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    email: Mapped[str] = mapped_column(unique=True)
    password: Mapped[str]
    icon: Mapped[str | None] = mapped_column(default=None)
    banner: Mapped[str | None] = mapped_column(default=None)


@mapped_as_dataclass(table_registry, kw_only=True)
class Tag:
    __tablename__ = 'tag'

    id: Mapped[int] = mapped_column(init=False, primary_key=True)
    name: Mapped[str] = mapped_column(String(150))
    color: Mapped[str] = mapped_column(String(7), default='#6B7280')
    user_id: Mapped[int] = mapped_column(
        ForeignKey('user.id', ondelete='CASCADE')
    )

    __table_args__ = (
        UniqueConstraint('user_id', 'name', name='uq_tag_user_name'),
    )


class TaskPriority(str, Enum):
    LOW = 'low'
    MEDIUM = 'medium'
    HIGH = 'high'


class TaskStatus(str, Enum):
    PENDING = 'pending'
    IN_PROGRESS = 'in_progress'
    DONE = 'done'


@mapped_as_dataclass(table_registry, kw_only=True)
class Task(TimestampMixin):
    __tablename__ = 'task'

    id: Mapped[int] = mapped_column(init=False, primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    text: Mapped[str] = mapped_column(Text)
    day: Mapped[date | None] = mapped_column(default=None)
    start_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), default=None
    )
    end_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), default=None
    )
    checklist_items: Mapped[list['ChecklistItem']] = relationship(
        init=False,
        order_by='ChecklistItem.position',
        cascade='all, delete-orphan',
        passive_deletes=True,
    )
    priority: Mapped[TaskPriority] = mapped_column(
        SQLEnum(
            TaskPriority,
            native_enum=False,
            values_callable=lambda enum: [item.value for item in enum],
            length=30,
        ),
        default=TaskPriority.LOW,
        server_default=TaskPriority.LOW.value,
    )
    status: Mapped[TaskStatus] = mapped_column(
        SQLEnum(
            TaskStatus,
            native_enum=False,
            values_callable=lambda enum: [item.value for item in enum],
            length=30,
        ),
        default=TaskStatus.PENDING,
        server_default=TaskStatus.PENDING.value,
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey('user.id', ondelete='CASCADE')
    )
    tag_id: Mapped[int | None] = mapped_column(
        ForeignKey('tag.id', ondelete='SET NULL'), nullable=True, default=None
    )

    __table_args__ = (
        UniqueConstraint('user_id', 'name', name='uq_task_user_name'),
    )


@mapped_as_dataclass(table_registry, kw_only=True)
class Note(TimestampMixin):
    __tablename__ = 'notes'

    id: Mapped[int] = mapped_column(init=False, primary_key=True)
    title: Mapped[str]
    content: Mapped[str] = mapped_column(Text)
    user_id: Mapped[int] = mapped_column(
        ForeignKey('user.id', ondelete='CASCADE')
    )
    tag_id: Mapped[int | None] = mapped_column(
        ForeignKey('tag.id', ondelete='SET NULL'), default=None
    )

    __table_args__ = (
        UniqueConstraint('user_id', 'title', name='uq_note_user_title'),
    )


@mapped_as_dataclass(table_registry, kw_only=True)
class ChecklistItem:
    __tablename__ = 'checklist'

    id: Mapped[int] = mapped_column(init=False, primary_key=True)
    text: Mapped[str] = mapped_column(String(150))
    done: Mapped[bool] = mapped_column(default=False)
    position: Mapped[int]
    task_id: Mapped[int] = mapped_column(
        ForeignKey('task.id', ondelete='CASCADE')
    )

    __table_args__ = (
        UniqueConstraint('task_id', 'text', name='uq_checklist_task_text'),
    )
