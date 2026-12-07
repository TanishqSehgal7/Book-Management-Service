from passlib.context import CryptContext
import jwt
from datetime import datetime, timedelta
from src.config import Config
import uuid
import logging
from src.errors_exceptions import InvalidTokenException, RevokedTokenException

password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

ACCESS_TOKEN_EXPIRE_MINUTES = 3600  # Token expiration time in minutes
REFRESH_TOKEN_EXPIRE_MINUTES = 43200 # Refresh token expiration time in minutes

def _truncate_to_bcrypt_limit(password: str) -> str:
    return password.encode("utf-8")[:72].decode("utf-8", errors="ignore")

def generate_password_hash(password: str) -> str:
    hash = password_context.hash(_truncate_to_bcrypt_limit(password))
    return hash

def verify_password(plain_password: str, hashed_password: str) -> bool:
    verified_password = password_context.verify(_truncate_to_bcrypt_limit(plain_password), hashed_password)
    return verified_password

def create_access_token(data: dict, expiry: timedelta = None, refresh: bool = False) -> str:
    payload = {}
    payload['user'] = data
    payload['exp'] = (datetime.now() + (expiry if expiry else timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))).timestamp()
    payload['jti'] = str(uuid.uuid4())  # Unique identifier for the token
    payload['refresh'] = refresh
    token = jwt.encode(
        payload = payload,
        key =  Config.JWT_SECRET_KEY,
        algorithm = Config.JWT_ALGORITHM
    )
    logging.info(f"Generated token: {token}")  # Log the generated token
    return token


def decode_access_token(token: str) -> dict:
    try:
        token_data = jwt.decode(
            jwt=token,
            key=Config.JWT_SECRET_KEY,
            algorithms=[Config.JWT_ALGORITHM]
        )
        logging.info(f"Decoded token data: {token_data}")  # Log the decoded token data
        return token_data
    except jwt.ExpiredSignatureError:
        logging.error("Token has expired")  # Log the error
        raise RevokedTokenException
    except jwt.InvalidTokenError:
        logging.error("Invalid token")  # Log the error
        raise InvalidTokenException

