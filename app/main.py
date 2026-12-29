# FastAPI imports.
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

# Database dependency.
from app.db import get_db, create_tables

# Database models.
from app.models import User, Event

# Pydantic schemas.
from app.schemas import (
    UserCreate,
    UserResponse,
    UserLogin,
    EventCreate,
    EventUpdate,
    EventResponse,
    RegistrationResponse,
    Token
)

# Authentication functions.
from app.auth import (
    hash_password,
    verify_password,
    create_access_token
)

# Authentication dependency.
from app.dependencies import get_current_user

# Business logic functions.
from app.services import (
    create_event,
    get_event,
    get_events,
    update_event,
    delete_event,
    create_registration,
    get_event_registrations,
    cancel_registration
)

# SQLAlchemy query tools.
from sqlalchemy import select

# Date filtering.
from datetime import datetime, timezone


# Create the FastAPI application.
app = FastAPI(
    title="Corporate Event Management API",
    description="API for managing corporate events and registrations.",
    version="1.0.0"
)


# Create database tables when the application starts.
@app.on_event("startup")
async def startup():
    await create_tables()


# ==========================================
# AUTHENTICATION ENDPOINTS
# ==========================================

# Register a new user.
@app.post(
    "/auth/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Authentication"]
)
async def register_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):

    # Check whether the email already exists.
    result = await db.execute(
        select(User).where(User.email == user_data.email)
    )

    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=409,
            detail="Email is already registered"
        )

    # Hash the password before storing it.
    new_user = User(
        name=user_data.name,
        email=user_data.email,
        hashed_password=hash_password(user_data.password)
    )

    db.add(new_user)

    try:
        await db.commit()
        await db.refresh(new_user)

    except IntegrityError:
        await db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Email is already registered"
        )

    return new_user


# Log in an existing user.
@app.post(
    "/auth/login",
    response_model=Token,
    tags=["Authentication"]
)
async def login_user(
    login_data: UserLogin,
    db: AsyncSession = Depends(get_db)
):

    # Find the user using their email.
    result = await db.execute(
        select(User).where(User.email == login_data.email)
    )

    user = result.scalar_one_or_none()

    # Verify the password.
    if user is None or not verify_password(
        login_data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )

    # Generate a JWT containing the user's ID.
    access_token = create_access_token(
        data={"sub": str(user.id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# ==========================================
# EVENT ENDPOINTS
# ==========================================

# Create a new event.
@app.post(
    "/events",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Events"]
)
async def add_event(
    event_data: EventCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return await create_event(db, event_data)


# Get all events with pagination and filters.
@app.get(
    "/events",
    tags=["Events"]
)
async def list_events(
    skip: int = 0,
    limit: int = 10,
    search: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    db: AsyncSession = Depends(get_db)
):

    # Validate pagination values.
    if skip < 0 or limit < 1 or limit > 100:
        raise HTTPException(
            status_code=400,
            detail="Invalid pagination values"
        )

    # Validate date range.
    if date_from and date_to and date_from > date_to:
        raise HTTPException(
            status_code=400,
            detail="date_from cannot be later than date_to"
        )

    events, total = await get_events(
        db,
        skip=skip,
        limit=limit,
        search=search,
        date_from=date_from,
        date_to=date_to
    )

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "events": events
    }


# Get one event by ID.
@app.get(
    "/events/{event_id}",
    response_model=EventResponse,
    tags=["Events"]
)
async def retrieve_event(
    event_id: int,
    db: AsyncSession = Depends(get_db)
):

    event = await get_event(db, event_id)

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return event


# Update an event.
@app.put(
    "/events/{event_id}",
    response_model=EventResponse,
    tags=["Events"]
)
async def edit_event(
    event_id: int,
    event_data: EventUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    event = await get_event(db, event_id)

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    try:
        return await update_event(db, event, event_data)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# Delete an event.
@app.delete(
    "/events/{event_id}",
    status_code=status.HTTP_200_OK,
    tags=["Events"]
)
async def remove_event(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    event = await get_event(db, event_id)

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    await delete_event(db, event)

    return {"message": "Event deleted successfully"}


# ==========================================
# REGISTRATION ENDPOINTS
# ==========================================

# Register the authenticated user for an event.
@app.post(
    "/events/{event_id}/registrations",
    response_model=RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Registrations"]
)
async def register_for_event(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    try:
        return await create_registration(
            db,
            event_id,
            current_user.id
        )

    except ValueError as error:
        message = str(error)

        if message == "Event not found":
            code = 404
        else:
            code = 409

        raise HTTPException(
            status_code=code,
            detail=message
        )

    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Registration conflicts with an existing registration"
        )


# Get registrations for an event.
@app.get(
    "/events/{event_id}/registrations",
    response_model=list[RegistrationResponse],
    tags=["Registrations"]
)
async def list_registrations(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    event = await get_event(db, event_id)

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return await get_event_registrations(db, event_id)


# Cancel the authenticated user's registration.
@app.delete(
    "/registrations/{registration_id}",
    tags=["Registrations"]
)
async def remove_registration(
    registration_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    registration = await cancel_registration(
        db,
        registration_id,
        current_user.id
    )

    if registration is None:
        raise HTTPException(
            status_code=404,
            detail="Registration not found"
        )

    return {"message": "Registration cancelled successfully"}