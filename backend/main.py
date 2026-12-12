
from fastapi import FastAPI, Depends, HTTPException, Response
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey, update
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from typing import Optional

from database import engine, Base, SessionLocal
from models import Event, User

from schemas import (
    EventCreate,
    EventResponse,
    EventUpdate,
    UserCreate,
    UserResponse,
    UserLogin,
    TokenResponse
)

from auth import (
    hash_password,
    verify_password,
    create_access_token,
    verify_access_token
)


# --------------------------------------------------
# SECURITY
# --------------------------------------------------

security = HTTPBearer()

app = FastAPI(
    title="Event Ticket Booking System",
    description="Event management and ticket booking API",
    version="1.0.0"
)


# --------------------------------------------------
# BOOKING DATABASE MODEL
# --------------------------------------------------

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    ticket_count = Column(Integer, nullable=False)
    price_per_ticket = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    booked_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    status = Column(String, default="confirmed", nullable=False)


# --------------------------------------------------
# REQUEST MODELS
# --------------------------------------------------

class BookingRequest(BaseModel):
    ticket_count: int = Field(ge=1)


class AddSeatsRequest(BaseModel):
    seats: int = Field(ge=1)


# --------------------------------------------------
# CREATE DATABASE TABLES
# --------------------------------------------------

Base.metadata.create_all(bind=engine)


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# --------------------------------------------------
# DATE HELPER
# --------------------------------------------------

def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def normalize_datetime(value):
    if value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


# --------------------------------------------------
# AUTHENTICATION
# --------------------------------------------------

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    payload = verify_access_token(credentials.credentials)

    try:
        user_id = int(payload["sub"])
    except (KeyError, ValueError, TypeError):
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user


def require_admin(
    current_user: User = Depends(get_current_user)
):
    if not current_user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    return current_user


# --------------------------------------------------
# HOME API
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Event Ticket Booking API is running"
    }


# --------------------------------------------------
# REGISTER API
# --------------------------------------------------

@app.post(
    "/api/auth/register",
    response_model=UserResponse,
    status_code=201
)
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    new_user = User(
        name=user_data.name,
        email=user_data.email,
        hashed_password=hash_password(user_data.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


# --------------------------------------------------
# LOGIN API
# --------------------------------------------------

@app.post("/api/auth/login", response_model=TokenResponse)
def login_user(
    login_data: UserLogin,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == login_data.email
    ).first()

    if not user or not verify_password(
        login_data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_access_token({
        "sub": str(user.id),
        "is_admin": user.is_admin
    })

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# --------------------------------------------------
# CURRENT USER API
# --------------------------------------------------

@app.get("/api/auth/me", response_model=UserResponse)
def get_logged_in_user(
    current_user: User = Depends(get_current_user)
):
    return current_user


# --------------------------------------------------
# CREATE EVENT API - ADMIN ONLY
# --------------------------------------------------

@app.post("/api/events", response_model=EventResponse)
def create_event(
    event: EventCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    existing = db.query(Event).filter(
        Event.event_code == event.event_code
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Event code already exists"
        )

    event_data = event.model_dump()
    event_data["date_time"] = normalize_datetime(
        event_data["date_time"]
    )

    if event_data["date_time"] <= utc_now():
        raise HTTPException(
            status_code=400,
            detail="Event must be in the future"
        )

    if event_data["seats_available"] < 1:
        raise HTTPException(
            status_code=400,
            detail="At least one seat is required"
        )

    if event_data["ticket_price"] < 0:
        raise HTTPException(
            status_code=400,
            detail="Ticket price cannot be negative"
        )

    new_event = Event(**event_data)

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return new_event


# --------------------------------------------------
# GET UPCOMING EVENTS API
# --------------------------------------------------

@app.get("/api/events", response_model=list[EventResponse])
def get_events(db: Session = Depends(get_db)):
    return db.query(Event).filter(
        Event.date_time > utc_now()
    ).order_by(Event.date_time).all()


# --------------------------------------------------
# SEARCH EVENTS API
# --------------------------------------------------

@app.get("/api/events/search", response_model=list[EventResponse])
def search_events(
    name: Optional[str] = None,
    venue: Optional[str] = None,
    category: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Event).filter(
        Event.date_time > utc_now()
    )

    if name:
        query = query.filter(Event.name.ilike(f"%{name}%"))

    if venue:
        query = query.filter(Event.venue.ilike(f"%{venue}%"))

    if category:
        query = query.filter(Event.category.ilike(f"%{category}%"))

    if start_date:
        query = query.filter(
            Event.date_time >= normalize_datetime(start_date)
        )

    if end_date:
        query = query.filter(
            Event.date_time <= normalize_datetime(end_date)
        )

    if min_price is not None:
        query = query.filter(Event.ticket_price >= min_price)

    if max_price is not None:
        query = query.filter(Event.ticket_price <= max_price)

    return query.order_by(Event.date_time).all()


# --------------------------------------------------
# UPDATE EVENT API - ADMIN ONLY
# --------------------------------------------------

@app.put("/api/events/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    event_update: EventUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    update_data = event_update.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No update data provided"
        )

    if "event_code" in update_data:
        duplicate = db.query(Event).filter(
            Event.event_code == update_data["event_code"],
            Event.id != event_id
        ).first()

        if duplicate:
            raise HTTPException(
                status_code=400,
                detail="Event code already exists"
            )

    if "date_time" in update_data:
        update_data["date_time"] = normalize_datetime(
            update_data["date_time"]
        )

        if update_data["date_time"] <= utc_now():
            raise HTTPException(
                status_code=400,
                detail="Event must be in the future"
            )

    if "ticket_price" in update_data and update_data["ticket_price"] < 0:
        raise HTTPException(
            status_code=400,
            detail="Ticket price cannot be negative"
        )

    if "seats_available" in update_data and update_data["seats_available"] < 0:
        raise HTTPException(
            status_code=400,
            detail="Seats cannot be negative"
        )

    for key, value in update_data.items():
        setattr(event, key, value)

    db.commit()
    db.refresh(event)

    return event


# --------------------------------------------------
# DELETE EVENT API - ADMIN ONLY
# --------------------------------------------------

@app.delete("/api/events/{event_id}", status_code=204)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    existing_booking = db.query(Booking).filter(
        Booking.event_id == event_id,
        Booking.status == "confirmed"
    ).first()

    if existing_booking:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete an event with confirmed bookings"
        )

    db.delete(event)
    db.commit()

    return Response(status_code=204)


# --------------------------------------------------
# ADD SEATS API - ADMIN ONLY
# --------------------------------------------------

@app.post("/api/events/{event_id}/add-seats")
def add_seats(
    event_id: int,
    seat_data: AddSeatsRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    event.seats_available += seat_data.seats

    db.commit()
    db.refresh(event)

    return {
        "message": "Seats added successfully",
        "event_id": event.id,
        "seats_available": event.seats_available
    }


# --------------------------------------------------
# BOOK TICKETS API
# --------------------------------------------------

@app.post("/api/events/{event_id}/book")
def book_tickets(
    event_id: int,
    booking_data: BookingRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    if normalize_datetime(event.date_time) <= utc_now():
        raise HTTPException(
            status_code=400,
            detail="Cannot book a past event"
        )

    ticket_count = booking_data.ticket_count

    # Atomically reserve available seats.
    result = db.execute(
        update(Event)
        .where(
            Event.id == event_id,
            Event.seats_available >= ticket_count
        )
        .values(
            seats_available=Event.seats_available - ticket_count
        )
    )

    if result.rowcount != 1:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Not enough seats available"
        )

    total_price = event.ticket_price * ticket_count

    new_booking = Booking(
        user_id=current_user.id,
        event_id=event.id,
        ticket_count=ticket_count,
        price_per_ticket=event.ticket_price,
        total_price=total_price,
        status="confirmed"
    )

    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    return {
        "message": "Tickets booked successfully",
        "booking_id": new_booking.id,
        "event_id": new_booking.event_id,
        "event_name": event.name,
        "ticket_count": new_booking.ticket_count,
        "price_per_ticket": new_booking.price_per_ticket,
        "total_price": new_booking.total_price,
        "booked_at": new_booking.booked_at,
        "status": new_booking.status
    }


# --------------------------------------------------
# MY BOOKINGS API
# --------------------------------------------------

@app.get("/api/bookings/me")
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    bookings = db.query(Booking).filter(
        Booking.user_id == current_user.id
    ).order_by(Booking.booked_at.desc()).all()

    result = []

    for booking in bookings:
        event = db.query(Event).filter(
            Event.id == booking.event_id
        ).first()

        result.append({
            "booking_id": booking.id,
            "event_id": booking.event_id,
            "event_name": event.name if event else "Event unavailable",
            "ticket_count": booking.ticket_count,
            "price_per_ticket": booking.price_per_ticket,
            "total_price": booking.total_price,
            "booked_at": booking.booked_at,
            "status": booking.status
        })

    return result


# --------------------------------------------------
# CANCEL BOOKING API
# --------------------------------------------------

@app.post("/api/bookings/{booking_id}/cancel")
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    if booking.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You can only cancel your own booking"
        )

    if booking.status == "cancelled":
        raise HTTPException(
            status_code=400,
            detail="Booking is already cancelled"
        )

    event = db.query(Event).filter(
        Event.id == booking.event_id
    ).first()

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    if normalize_datetime(event.date_time) <= utc_now():
        raise HTTPException(
            status_code=400,
            detail="Cannot cancel after the event has started"
        )

    event.seats_available += booking.ticket_count
    booking.status = "cancelled"

    db.commit()

    return {
        "message": "Booking cancelled successfully",
        "booking_id": booking.id,
        "status": booking.status,
        "seats_available": event.seats_available
    }





