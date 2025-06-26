from datetime import datetime, timedelta
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import ValidationError
from loguru import logger

from app.business_logic.exceptions import AuthenticationException
from app.models.auth import TokenData

# Configuration
SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"  # Change this in production!
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

CRYPTOGRAPHY_CONTEXT = CryptContext(schemes=["bcrypt"], deprecated="auto")
OAUTH2_SCHEME = OAuth2PasswordBearer(tokenUrl="auth/token")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    logger.debug("Verifying password")
    result = CRYPTOGRAPHY_CONTEXT.verify(plain_password, hashed_password)
    if not result:
        raise AuthenticationException("Incorrect credentials", expected_auth_type="Bearer")
    logger.debug("Password verification successful")
    return True


def get_password_hash(password: str) -> str:
    logger.debug("Hashing password")
    hashed = CRYPTOGRAPHY_CONTEXT.hash(password)
    logger.debug("Password hashed successfully")
    return hashed


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    logger.debug("Creating access token", user=data.get("sub"))
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    logger.info("Access token created successfully", user=data.get("sub"), expires=expire.isoformat())
    return encoded_jwt


async def get_current_user(token: str = Depends(OAUTH2_SCHEME)) -> TokenData:
    logger.debug("Getting current user from token")
    credentials_exception = AuthenticationException("Could not validate credentials", expected_auth_type="Bearer")

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
        logger.debug("Token validated successfully", username=username)
    except (JWTError, ValidationError):
        raise credentials_exception
    return token_data
