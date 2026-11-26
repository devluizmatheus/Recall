from http import HTTPStatus

from fastapi import APIRouter, Depends, HTTPException

from recall.schemas import UserCreateSchema, UserSchema
from recall.security import get_password_hash, verify_password, create_access_token


router = APIRouter(prefix="/users", tags=["users"])
