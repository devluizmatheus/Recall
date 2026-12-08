from http import HTTPStatus

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from recall.database import T_Session
from recall.models.models import User
from recall.schemas import Token, UserCreateSchema, UserSchema
from recall.security import (
    T_CurrentUser,
    create_access_token,
    get_password_hash,
    verify_password,
)

router = APIRouter(prefix='/users', tags=['users'])


@router.post('/token', response_model=Token)
async def UserLogin(
    session: T_Session, form_data: OAuth2PasswordRequestForm = Depends()
):
    user = await session.scalar(
        select(User).where(User.email == form_data.username)
    )

    if not user:
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail='Incorrect email or password',
        )

    if not verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail='Incorrect email or password',
        )

    access_token = create_access_token(data={'sub': user.email})

    return {'access_token': access_token, 'token_type': 'bearer'}


@router.get('/me', response_model=UserSchema)
def Profile(current_user: T_CurrentUser):
    return current_user


@router.post('/', status_code=HTTPStatus.CREATED, response_model=UserSchema)
async def UserCreate(user: UserCreateSchema, session: T_Session):
    db_user = await session.scalar(
        select(User).where((User.email == user.email))
    )

    if db_user:
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT,
            detail='Email already exists',
        )

    db_user = User(
        name=user.name,
        email=user.email,
        password=get_password_hash(user.password),
        icon=user.icon,
        banner=user.banner,
    )

    session.add(db_user)
    await session.commit()
    await session.refresh(db_user)

    return db_user


@router.put('/me', response_model=UserSchema)
async def UserUpdate(
    user: UserCreateSchema, session: T_Session, current_user: T_CurrentUser
):

    try:
        current_user.name = user.name
        current_user.email = user.email
        current_user.password = get_password_hash(user.password)
        current_user.icon = user.icon
        current_user.banner = user.banner

        await session.commit()
        await session.refresh(current_user)

        return current_user

    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT,
            detail='Email already exists',
        )


@router.delete('/me')
async def UserDelete(
    session: T_Session,
    current_user: T_CurrentUser,
):
    await session.delete(current_user)
    await session.commit()

    return {'message': 'User Delete'}
