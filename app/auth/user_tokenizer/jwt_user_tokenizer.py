from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from loguru import logger
from pydantic import ValidationError

from app.business_logic.exceptions import AuthenticationException
from app.auth.user_tokenizer.user_tokenizer import UserTokenizer
from app.models.auth import Token, TokenData
from app.models.user import UserResource, UserAuthData


class JwtUserTokenizer(UserTokenizer):
    """JWT implementation of UserTokenizer."""

    def __init__(self, secret_key: str, algorithm: str = "HS256", access_token_expire_minutes: int = 30):
        self._secret_key = secret_key
        self._algorithm = algorithm
        self._access_token_expire_minutes = access_token_expire_minutes

    def create_token(self, user: UserResource, expires_delta: Optional[timedelta] = None) -> Token:
        """Create a JWT token for a user."""
        logger.debug("Creating access token for user", username=user.username, user_id=user.id)
        
        if expires_delta:
            expire = datetime.now() + expires_delta
        else:
            expire = datetime.now() + timedelta(minutes=self._access_token_expire_minutes)

        data = TokenData(sub=user.id, role=user.role, exp=int(expire.timestamp())).model_dump(mode='json', by_alias=True)
        encoded_jwt = jwt.encode(data, self._secret_key, algorithm=self._algorithm)
        
        logger.info("Access token created for user", username=user.username, user_id=user.id)
        return Token(access_token=encoded_jwt, token_type="bearer")

    def validate_token(self, token: str) -> UserAuthData:
        """Validate a JWT token and extract the username."""
        logger.debug("Validating JWT token")

        try:
            raw_payload = jwt.decode(token, self._secret_key, algorithms=[self._algorithm])
            token_data = TokenData.model_validate(raw_payload)
            logger.debug("JWT token validated successfully", user_id=token_data.user_id)
            return UserAuthData(
                id=token_data.user_id,
                role=token_data.role
            )
        except JWTError as e:
            raise AuthenticationException('Bad auth token', expected_auth_type='Bearer') from e
        except ValidationError as e:
            raise AuthenticationException('Malformed auth token', expected_auth_type='Bearer') from e