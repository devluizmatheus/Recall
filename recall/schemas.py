from datetime import date

from enum import Enum

from pydantic import (
    BaseModel, EmailStr, field_validator, 
    model_validator, Field, ConfigDict
)

class Token(BaseModel):
    access_token: str
    token_type: str


class UserBase(BaseModel):
    name: str
    email: EmailStr
    icon: str | None = None
    banner: str | None = None


class UserCreateSchema(UserBase):
    password_hash: str
    confirm_password: str

    @field_validator('password_hash')
    @classmethod
    def password_verify(cls, value: str) -> str:
        if len(value) < 8:
            raise ValueError('A senha deve conter pelo menos 8 caracteres')

        if not any(c in '!@#$%&*' for c in value):
            raise ValueError('A senha deve conter pelo menos um caractere especial')

        if not any(char.isdigit() for char in value):
            raise ValueError('A senha deve conter pelo menos um número')

        if not any(c.isupper() for c in value):
            raise ValueError('A senha deve conter pelo menos uma letra maiúscula')
        
        return value

    @model_validator(mode='after')
    def passwords_match(self):
        if self.password_hash != self.confirm_password:
            raise ValueError('As senhas não coincidem')
        return self


class UserSchema(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class SubjectBase(BaseModel):
    name: str
    color: str = Field(default='#6B7280', pattern=r'^#[0-9A-Fa-f]{6}$')


class SubjectSchema(SubjectBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int


class Priority(str, Enum):
    LOW = 'low'
    MEDIUM = 'medium'
    HIGH = 'high'


class TaskBase(BaseModel):
    name: str
    text: str
    due_date: date | None = None
    priority: Priority = Priority.LOW
    done: bool = False
    subject_id: int


class TaskSchema(TaskBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int


class NoteBase(BaseModel):
    title: str
    content: str
    subject_id: int


class NoteSchema(NoteBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int


class ChecklistItemBase(BaseModel):
    name: str
    done: bool = False
    position: int
    task_id: int


class ChecklistItemSchema(ChecklistItemBase):
    model_config = ConfigDict(from_attributes=True)

    id: int