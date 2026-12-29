# FastAPI security and dependency tools.
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# SQLAlchemy database tools.
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

# JWT error handling.
import jwt

# Application imports.
from app.db import get_db
from app.models import User
from app.auth import decode_access_token


# Extract Bearer tokens from incoming requests.
bearer_scheme = HTTPBearer()


# Identify the currently authenticated user.
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db)
):

    # Extract the actual JWT string.
    token = credentials.credentials

    # Error returned when authentication fails.
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        # Decode and verify the JWT.
        payload = decode_access_token(token)

        # Extract the user ID.
        user_id = payload.get("sub")

        if user_id is None:
            raise credentials_exception

        user_id = int(user_id)

    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise credentials_exception

    # Find the user in the database.
    result = await db.execute(
        select(User).where(User.id == user_id)
    )

    user = result.scalar_one_or_none()

    if user is None:
        raise credentials_exception

    return user