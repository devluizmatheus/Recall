from http import HTTPStatus

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from sqlalchemy.exc import IntegrityError

from sqlalchemy import select

from recall.schemas import UserSchema, UserCreateSchema, Token
from recall.security import get_password_hash, verify_password, create_access_token, get_current_user
from recall.database import T_Session
from recall.models.models import User


router = APIRouter(prefix="/users", tags=["users"])


@router.post('/token', response_model=Token)
def UserLogin(
    session: T_Session,
    form_data: OAuth2PasswordRequestForm = Depends()
):
    user = session.scalar(select(User).where(User.email == form_data.username))

    if not user:
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail='Incorrect email or password'
        )

    if not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail='Incorrect email or password'
        )

    access_token = create_access_token(data={'sub': user.email})

    return {'access_token': access_token, 'token_type': 'bearer'}


@router.get("/me", response_model=UserSchema)
def Profile(current_user: User = Depends(get_current_user)):
    return current_user


@router.post("/", status_code=HTTPStatus.CREATED, response_model=UserSchema)
def UserCreate(user: UserCreateSchema, session: T_Session):
    db_user = session.scalar(
        select(User).where(
            (User.email == user.email)
        )
    )

    if db_user:
        if db_user.email == user.email:
            raise HTTPException(
                status_code=HTTPStatus.CONFLICT,
                detail='Email already exists',
            )


    db_user = User(
        name=user.name,
        email=user.email,
        password_hash=get_password_hash(user.password_hash),
        icon=user.icon,
        banner=user.banner,
    )

    session.add(db_user)
    session.commit()
    session.refresh(db_user)

    return db_user


@router.put('/me', response_model=UserSchema)
def UserUpdate(
    user: UserCreateSchema, 
    session: T_Session, 
    current_user: User = Depends(get_current_user)
):

    try:

        current_user.name = user.name
        current_user.email = user.email
        current_user.password_hash = get_password_hash(user.password_hash)
        current_user.icon = user.icon
        current_user.banner = user.banner

        session.commit()
        session.refresh(current_user)

        return current_user

    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT,
            detail="Email already exists",
        )


@router.delete('/')
def UserDelete(
    session: T_Session, 
    current_user: User = Depends(get_current_user),
):
    session.delete(current_user)
    session.commit()

    return {'message': 'User Delete'}

