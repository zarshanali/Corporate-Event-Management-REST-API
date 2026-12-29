# Import Pydantic tools for data validation.
from pydantic import BaseModel, EmailStr, Field, ConfigDict

# Import datetime for event dates and timestamps.
from datetime import datetime


# -----------------------------------
# USER SCHEMAS
# -----------------------------------

# Data required when creating a user account.
class UserCreate(BaseModel):

    name: str = Field(min_length=2, max_length=100)

    email: EmailStr

    password: str = Field(min_length=8, max_length=128)


# Data returned when displaying user information.
class UserResponse(BaseModel):

    id: int
    name: str
    email: EmailStr
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# -----------------------------------
# LOGIN SCHEMA
# -----------------------------------

class UserLogin(BaseModel):

    email: EmailStr

    password: str


# -----------------------------------
# EVENT SCHEMAS
# -----------------------------------

# Data required to create an event.
class EventCreate(BaseModel):

    title: str = Field(min_length=3, max_length=200)

    description: str | None = None

    date: datetime

    location: str = Field(min_length=2, max_length=255)

    max_capacity: int = Field(gt=0)


# Data required to update an event.
class EventUpdate(BaseModel):

    title: str | None = Field(default=None, min_length=3, max_length=200)

    description: str | None = None

    date: datetime | None = None

    location: str | None = Field(default=None, min_length=2, max_length=255)

    max_capacity: int | None = Field(default=None, gt=0)


# Data returned when displaying an event.
class EventResponse(BaseModel):

    id: int
    title: str
    description: str | None
    date: datetime
    location: str
    max_capacity: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# -----------------------------------
# REGISTRATION SCHEMAS
# -----------------------------------

class RegistrationResponse(BaseModel):

    id: int
    user_id: int
    event_id: int
    registered_at: datetime

    model_config = ConfigDict(from_attributes=True)


# -----------------------------------
# JWT TOKEN SCHEMA
# -----------------------------------

class Token(BaseModel):

    access_token: str

    token_type: str = "bearer"