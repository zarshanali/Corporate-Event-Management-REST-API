# SQLAlchemy tools for database queries.
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

# Import database models.
from app.models import Event, Registration

# Import event schemas.
from app.schemas import EventCreate, EventUpdate


# ==========================================
# EVENT SERVICES
# ==========================================

# Create a new event.
async def create_event(db: AsyncSession, event_data: EventCreate):

    new_event = Event(**event_data.model_dump())

    db.add(new_event)
    await db.commit()
    await db.refresh(new_event)

    return new_event


# Get one event using its ID.
async def get_event(db: AsyncSession, event_id: int):

    result = await db.execute(
        select(Event).where(Event.id == event_id)
    )

    return result.scalar_one_or_none()


# Get events with pagination and optional filters.
async def get_events(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 10,
    search: str | None = None,
    date_from=None,
    date_to=None
):

    query = select(Event)

    # Search event titles.
    if search:
        query = query.where(Event.title.ilike(f"%{search}%"))

    # Filter events from a particular date.
    if date_from:
        query = query.where(Event.date >= date_from)

    # Filter events up to a particular date.
    if date_to:
        query = query.where(Event.date <= date_to)

    # Count matching events before pagination.
    count_query = select(func.count()).select_from(query.subquery())

    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    # Apply pagination and sorting.
    query = query.order_by(Event.date.asc()).offset(skip).limit(limit)

    result = await db.execute(query)

    return result.scalars().all(), total


# Update an existing event.
async def update_event(
    db: AsyncSession,
    event: Event,
    event_data: EventUpdate
):

    # Only update fields supplied by the client.
    update_data = event_data.model_dump(exclude_unset=True)

    # Do not allow required database fields to become NULL.
    required_fields = {"title", "date", "location", "max_capacity"}

    for field in required_fields:
        if field in update_data and update_data[field] is None:
            raise ValueError(f"{field} cannot be null")

    # Do not reduce capacity below existing registrations.
    if (
        "max_capacity" in update_data
        and update_data["max_capacity"] is not None
    ):
        count_result = await db.execute(
            select(func.count())
            .select_from(Registration)
            .where(Registration.event_id == event.id)
        )

        current_registrations = count_result.scalar_one()

        if update_data["max_capacity"] < current_registrations:
            raise ValueError(
                "Capacity cannot be lower than existing registrations"
            )

    # Apply the updates.
    for field, value in update_data.items():
        setattr(event, field, value)

    await db.commit()
    await db.refresh(event)

    return event


# Delete an event.
async def delete_event(db: AsyncSession, event: Event):

    await db.delete(event)
    await db.commit()


# ==========================================
# REGISTRATION SERVICES
# ==========================================

# Register a user for an event.
async def create_registration(
    db: AsyncSession,
    event_id: int,
    user_id: int
):

    try:
        # Lock the event row while checking capacity.
        # This prevents simultaneous requests from exceeding capacity.
        result = await db.execute(
            select(Event)
            .where(Event.id == event_id)
            .with_for_update()
        )

        event = result.scalar_one_or_none()

        if event is None:
            raise ValueError("Event not found")

        # Check whether the user already registered.
        duplicate_result = await db.execute(
            select(Registration).where(
                Registration.event_id == event_id,
                Registration.user_id == user_id
            )
        )

        if duplicate_result.scalar_one_or_none():
            raise ValueError("User is already registered for this event")

        # Count existing registrations.
        count_result = await db.execute(
            select(func.count())
            .select_from(Registration)
            .where(Registration.event_id == event_id)
        )

        current_count = count_result.scalar_one()

        # Check event capacity.
        if current_count >= event.max_capacity:
            raise ValueError("Event has reached its maximum capacity")

        # Create the registration.
        registration = Registration(
            event_id=event_id,
            user_id=user_id
        )

        db.add(registration)
        await db.commit()
        await db.refresh(registration)

        return registration

    except (ValueError, IntegrityError):
        await db.rollback()

        # Convert database duplicate errors into a clear business error.
        # Other IntegrityErrors are also reported as registration conflicts.
        raise


# Get registrations for a particular event.
async def get_event_registrations(
    db: AsyncSession,
    event_id: int
):

    result = await db.execute(
        select(Registration)
        .where(Registration.event_id == event_id)
        .order_by(Registration.registered_at.desc())
    )

    return result.scalars().all()


# Cancel a user's own registration.
async def cancel_registration(
    db: AsyncSession,
    registration_id: int,
    user_id: int
):

    result = await db.execute(
        select(Registration).where(
            Registration.id == registration_id,
            Registration.user_id == user_id
        )
    )

    registration = result.scalar_one_or_none()

    if registration is None:
        return None

    await db.delete(registration)
    await db.commit()

    return registration