from http import HTTPStatus

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from recall.database import T_Session
from recall.models.models import User
from recall.schemas import Token, UserCreateSchema, UserBase, UserSchema
from recall.storage import delete_image, save_image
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
        select(User).where(User.email == user.email)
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
    )

    session.add(db_user)
    await session.commit()
    await session.refresh(db_user)

    return db_user


@router.put('/me', response_model=UserSchema)
async def UserUpdate(
    user: UserBase, session: T_Session, current_user: T_CurrentUser
):
    try:
        current_user.name = user.name
        current_user.email = user.email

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
async def UserDelete(session: T_Session, current_user: T_CurrentUser):
    icon, banner = current_user.icon, current_user.banner

    await session.delete(current_user)
    await session.commit()

    delete_image(icon)
    delete_image(banner)

    return {'message': 'User deleted'}


async def replace_image(session, user, field: str, file: UploadFile | None):
    old_path = getattr(user, field)
    new_path = await save_image(file, f'{field}s') if file else None

    setattr(user, field, new_path)
    await session.commit()
    await session.refresh(user)

    delete_image(old_path)
    return user


@router.post('/me/icon', response_model=UserSchema)
async def UploadIcon(
    file: UploadFile, session: T_Session, current_user: T_CurrentUser
):
    return await replace_image(session, current_user, 'icon', file)


@router.delete('/me/icon', response_model=UserSchema)
async def RemoveIcon(session: T_Session, current_user: T_CurrentUser):
    return await replace_image(session, current_user, 'icon', None)


@router.post('/me/banner', response_model=UserSchema)
async def UploadBanner(
    file: UploadFile, session: T_Session, current_user: T_CurrentUser
):
    return await replace_image(session, current_user, 'banner', file)


@router.delete('/me/banner', response_model=UserSchema)
async def RemoveBanner(session: T_Session, current_user: T_CurrentUser):
    return await replace_image(session, current_user, 'banner', None)