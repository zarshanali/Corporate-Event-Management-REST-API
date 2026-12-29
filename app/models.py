# Import SQLAlchemy column and relationship tools.
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    func
)

from sqlalchemy.orm import relationship

# Import our shared database Base class.
from app.db import Base


# -----------------------------------
# USER MODEL
# -----------------------------------

class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=False)

    email = Column(String(255), unique=True, index=True, nullable=False)

    hashed_password = Column(String(255), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    # One user can have multiple registrations.
    registrations = relationship(
        "Registration",
        back_populates="user"
    )


# -----------------------------------
# EVENT MODEL
# -----------------------------------

class Event(Base):

    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(200), nullable=False)

    description = Column(Text, nullable=True)

    date = Column(DateTime(timezone=True), nullable=False)

    location = Column(String(255), nullable=False)

    max_capacity = Column(Integer, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    # One event can have multiple registrations.
    registrations = relationship(
        "Registration",
        back_populates="event"
    )


# -----------------------------------
# REGISTRATION MODEL
# -----------------------------------

class Registration(Base):

    __tablename__ = "registrations"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    event_id = Column(
        Integer,
        ForeignKey("events.id", ondelete="CASCADE"),
        nullable=False
    )

    registered_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    # Prevent duplicate registrations.
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "event_id",
            name="unique_user_event"
        ),
    )

    # Connect registration to its user.
    user = relationship(
        "User",
        back_populates="registrations"
    )

    # Connect registration to its event.
    event = relationship(
        "Event",
        back_populates="registrations"
    )