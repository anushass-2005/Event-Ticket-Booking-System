
from pydantic import BaseModel, Field
from datetime import datetime


class EventCreate(BaseModel):
    event_code: str
    name: str
    venue: str
    category: str
    date_time: datetime
    ticket_price: float = Field(gt=0)
    seats_available: int = Field(ge=0)


class EventResponse(BaseModel):
    id: int
    event_code: str
    name: str
    venue: str
    category: str
    date_time: datetime
    ticket_price: float
    seats_available: int

    class Config:
        from_attributes = True


from typing import Optional


class EventUpdate(BaseModel):
    name: Optional[str] = None
    venue: Optional[str] = None
    category: Optional[str] = None
    date_time: Optional[datetime] = None
    ticket_price: Optional[float] = Field(default=None, gt=0)
    seats_available: Optional[int] = Field(default=None, ge=0)


from pydantic import EmailStr


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(min_length=8)


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    is_admin: bool

    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
