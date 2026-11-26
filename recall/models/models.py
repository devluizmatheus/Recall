from datetime import date

from enum import Enum

from sqlalchemy import Enum as SQLEnum

from sqlalchemy import String, DateTime, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_as_dataclass, mapped_column, registry

from .models_mixin import TimestampMixin, ActiveMixin

table_registry = registry()


@mapped_as_dataclass(table_registry, kw_only=True)
class User(TimestampMixin, ActiveMixin):
    __tablename__ = 'user'

    id: Mapped[int] = mapped_column(init=False, primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    icon: Mapped[str | None] = mapped_column(default=None)
    banner: Mapped[str | None] = mapped_column(default=None)


@mapped_as_dataclass(table_registry, kw_only=True)
class Subject:
    __tablename__ = 'subject'

    id: Mapped[int] = mapped_column(init=False, primary_key=True)
    name: Mapped[str] = mapped_column(String(150))
    color: Mapped[str] = mapped_column(String(7), default="#6B7280")
    user_id: Mapped[int] = mapped_column(
        ForeignKey('user.id')
    )


class Priority(str, Enum):
    LOW = 'low'
    MEDIUM = 'medium'
    HIGH = 'high'


@mapped_as_dataclass(table_registry, kw_only=True)
class Task(TimestampMixin):
    __tablename__ = 'task'

    id: Mapped[int] = mapped_column(init=False, primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    text: Mapped[str] = mapped_column(Text)
    due_date: Mapped[date | None] = mapped_column(default=None)
    priority: Mapped[Priority] = mapped_column(
        SQLEnum(
            Priority,
            native_enum=False,
            values_callable=lambda enum: [item.value for item in enum],
            length=30,
        ),
        default=Priority.LOW,
    )
    done: Mapped[bool] = mapped_column(default=False)
    user_id: Mapped[int] = mapped_column(
        ForeignKey('user.id')
    )
    subject_id: Mapped[int] = mapped_column(
        ForeignKey('subject.id')
    )


@mapped_as_dataclass(table_registry, kw_only=True)
class Note(TimestampMixin):
    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(init=False, primary_key=True)
    title: Mapped[str]
    content: Mapped[str] = mapped_column(Text)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    subject_id: Mapped[int | None] = mapped_column(
        ForeignKey("subject.id", ondelete="SET NULL"), default=None
    )


@mapped_as_dataclass(table_registry, kw_only=True)
class ChecklistItem:
    __tablename__ = 'checklist'

    id: Mapped[int] = mapped_column(init=False, primary_key=True)
    text: Mapped[str] = mapped_column(String(150))
    done: Mapped[bool] = mapped_column(default=False)
    position: Mapped[int]
    task_id: Mapped[int] = mapped_column(ForeignKey('task.id', ondelete='CASCADE'))

