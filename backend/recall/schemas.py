import re
from datetime import UTC, datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    computed_field,
    field_validator,
    model_validator,
)

from recall.models.models import TaskPriority, TaskStatus


class Token(BaseModel):
    access_token: str
    token_type: str


class UserBase(BaseModel):
    name: str
    email: EmailStr
    icon: str | None = None
    banner: str | None = None


class UserCreateSchema(UserBase):
    password: str
    password_confirm: str

    @field_validator('password')
    @classmethod
    def password_verify(cls, value: str) -> str:
        if len(value) < 8:
            raise ValueError('A senha deve conter pelo menos 8 caracteres')

        if not any(c in '!@#$%&*' for c in value):
            raise ValueError(
                'A senha deve conter pelo menos um caractere especial'
            )

        if not any(char.isdigit() for char in value):
            raise ValueError('A senha deve conter pelo menos um número')

        if not any(c.isupper() for c in value):
            raise ValueError(
                'A senha deve conter pelo menos uma letra maiúscula'
            )

        return value

    @model_validator(mode='after')
    def passwords_match(self):
        if self.password != self.password_confirm:
            raise ValueError('As senhas não coincidem')
        return self


class UserSchema(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class TagBase(BaseModel):
    name: str
    color: str = '#6B7280'

    @field_validator('color')
    @classmethod
    def validate_color(cls, value: str) -> str:
        if not re.fullmatch(r'#[0-9A-Fa-f]{6}', value):
            raise ValueError(
                'A cor deve estar no formato hexadecimal, ex: #FF5733'
            )
        return value.upper()


class TagSchema(TagBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int


class TaskBase(BaseModel):
    name: str
    text: str
    due_date: datetime | None = None
    priority: TaskPriority = TaskPriority.LOW
    status: TaskStatus = TaskStatus.PENDING

    tag_id: int

    @field_validator('due_date')
    @classmethod
    def to_utc(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)


class TaskSchema(TaskBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int

    @computed_field
    @property
    def is_overdue(self) -> bool:
        if self.due_date is None or self.status == TaskStatus.DONE:
            return False

        due = self.due_date
        if due.tzinfo is None:
            due = due.replace(tzinfo=UTC)

        return due < datetime.now(UTC)


class NoteBase(BaseModel):
    title: str
    content: str
    tag_id: int | None = None


class NoteSchema(NoteBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int


class ChecklistItemBase(BaseModel):
    text: str
    done: bool = False
    task_id: int


class ChecklistItemSchema(ChecklistItemBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    position: int


class ChecklistItemUpdate(BaseModel):
    text: str | None = None
    done: bool | None = None


class TaskWithChecklist(TaskSchema):
    checklist_items: list[ChecklistItemSchema]
