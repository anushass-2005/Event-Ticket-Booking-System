# Event Ticket Booking System

A full-stack web application that allows users to explore upcoming events, book tickets, and manage their bookings. Administrators can create and manage events and ticket availability.

## Project Overview

The Event Ticket Booking System is developed using React for the frontend and Python FastAPI for the backend. It uses SQLite for persistent data storage and JWT for authentication.

## Technologies Used

**Frontend**
- React.js
- HTML5
- CSS3
- Tailwind CSS
- JavaScript

**Backend**
- Python
- FastAPI
- SQLAlchemy
- JWT Authentication

**Database**
- SQLite

**Testing**
- Pytest
- FastAPI TestClient

**Tools**
- Visual Studio Code
- Git and GitHub
- Swagger UI

## Features

### User Features
- User registration and login.
- Secure JWT-based authentication.
- View upcoming events.
- Search events by name, venue and category.
- Filter events by date and ticket price.
- Book event tickets.
- View personal bookings.
- Cancel bookings before the event starts.

### Admin Features
- Create new events.
- Update existing events.
- Delete events.
- Add additional seats.
- Manage event information.

### Booking Management
- Check ticket availability.
- Prevent bookings when seats are insufficient.
- Store booking information and ticket price snapshots.
- Restore seats after successful cancellation.
- Prevent duplicate cancellation.
- Restrict users to cancelling their own bookings.

## Project Structure

```text
Event-Ticket-Booking-System/
│
├── backend/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   ├── auth.py
│   └── tests/
│       └── test_main.py
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── index.html
│
├── prompts/
│   └── AI conversation history
│
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/anushass-2005/Event-Ticket-Booking-System.git
cd Event-Ticket-Booking-System
```

### 2. Backend Setup

Open a terminal:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install fastapi uvicorn sqlalchemy "pydantic[email]" "python-jose[cryptography]" "passlib[bcrypt]" pytest httpx
```

Start the backend:

```bash
uvicorn main:app --reload
```

Backend URL:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the frontend:

```bash
npm run dev
```

Frontend URL:

http://localhost:5173

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/auth/register | Register user |
| POST | /api/auth/login | Login user |
| GET | /api/auth/me | Get current user |
| POST | /api/events | Create event (Admin) |
| GET | /api/events | View upcoming events |
| GET | /api/events/search | Search events |
| PUT | /api/events/{event_id} | Update event (Admin) |
| DELETE | /api/events/{event_id} | Delete event (Admin) |
| POST | /api/events/{event_id}/book | Book tickets |
| POST | /api/events/{event_id}/add-seats | Add seats (Admin) |
| GET | /api/bookings/me | View my bookings |
| POST | /api/bookings/{booking_id}/cancel | Cancel booking |

## Running Tests

From the backend directory, activate the virtual environment and run:

```bash
pytest -v
```

## Screenshots

Add screenshots of the following application pages after completing and testing the frontend:

1. Home page
2. Login page
3. Registration page
4. Events listing page
5. Event search page
6. Booking page
7. My Bookings page
8. Admin dashboard

## My AI Usage

AI tools were used as development assistance during this project.

AI assistance included:
- Understanding the project requirements.
- Planning the frontend and backend structure.
- Learning FastAPI, React and JWT authentication.
- Debugging development and configuration errors.
- Understanding API development and database integration.
- Preparing and reviewing test cases.
- Improving project documentation.

All generated code and suggestions should be reviewed, tested and understood before submission.

The complete AI conversation history is maintained in the `prompts/` directory, as required by the assessment.

## Author

**Anusha S S**

BE – Computer Science and Engineering

GitHub: https://github.com/anushass-2005

## Repository

https://github.com/anushass-2005/Event-Ticket-Booking-System
