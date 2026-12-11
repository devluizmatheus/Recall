import re
from datetime import UTC, date, datetime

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
    icon: str | None = None
    banner: str | None = None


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
    day: date | None = None
    start_at: datetime | None = None
    end_at: datetime | None = None
    priority: TaskPriority = TaskPriority.LOW
    status: TaskStatus = TaskStatus.PENDING 

    tag_id: int | None = None

    @field_validator('start_at', 'end_at')
    @classmethod
    def to_utc(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)

    @model_validator(mode='after')
    def check_period(self):
        if (self.start_at or self.end_at) and not self.day:
            raise ValueError('Escolha o dia antes do horário')
        if self.end_at and not self.start_at:
            raise ValueError('Defina o horário de início')
        if self.start_at and self.end_at and self.end_at <= self.start_at:
            raise ValueError('O fim precisa ser depois do início')
        return self


class TaskSchema(TaskBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int

    @computed_field
    @property
    def is_overdue(self) -> bool:
        if self.status == TaskStatus.DONE:
            return False

        limit = self.end_at or self.start_at
        if limit:
            if limit.tzinfo is None:
                limit = limit.replace(tzinfo=UTC)
            return limit < datetime.now(UTC)

        if self.day:
            return self.day < date.today()

        return False


class NoteBase(BaseModel):
    title: str
    content: str
    tag_id: int | None = None

    @field_validator('title')
    @classmethod
    def title_not_empty(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError('A nota precisa de um título')
        return value


class NoteSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    tag_id: int | None = None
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
