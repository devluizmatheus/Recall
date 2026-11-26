from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from jwt import encode

from pwdlib import PasswordHash


SECRET_KEY = "your_secret_key_here"
ALGORITHM = "HS256"
ACESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = PasswordHash.recommended()

def create_access_token(data: dict):
    to_enconde = data.copy()
    expire = datetime.now(tz=ZoneInfo("UTC")) + timedelta(
        minutes=ACESS_TOKEN_EXPIRE_MINUTES
    )
    to_enconde.update({"exp": expire})
    encoded_jwt = encode(to_enconde, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def get_password_hash(password: str):
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)

