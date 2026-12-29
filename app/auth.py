# Import password hashing tools.
from pwdlib import PasswordHash

# Import JWT tools.
import jwt

# Import datetime utilities.
from datetime import datetime, timedelta, timezone

# Import application settings.
from app.config import settings


# Create a password hashing object using Argon2.
password_hash = PasswordHash.recommended()


# Hash a plain-text password before storing it.
def hash_password(password: str) -> str:

    return password_hash.hash(password)


# Verify a login password against its stored hash.
def verify_password(password: str, hashed_password: str) -> bool:

    return password_hash.verify(password, hashed_password)


# Create a JWT access token.
def create_access_token(data: dict) -> str:

    # Copy the user information to avoid modifying the original dictionary.
    to_encode = data.copy()

    # Set the token expiration time.
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    # Add expiration to the token payload.
    to_encode.update({"exp": expire})

    # Sign and return the token.
    token = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    return token


# Decode and verify a JWT access token.
def decode_access_token(token: str):

    return jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM]
    )