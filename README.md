
<p align="center">
  <img
    src="EventFlow%20API%20Conference%20Banner.png"
    alt="EventFlow API - Corporate Event Management"
    width="100%"
  />
</p>

<p align="center">
  <img src="assets/eventflow-api-banner.png" alt="EventFlow API — Corporate Events and Employee Registration Backend" width="100%">
</p>

<h1 align="center">EventFlow API</h1>

<p align="center">
  A secure REST API for corporate event management, employee registration, and capacity control.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-REST%20API-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?logo=sqlalchemy&logoColor=white" alt="SQLAlchemy">
  <img src="https://img.shields.io/badge/JWT-Authentication-black?logo=jsonwebtokens&logoColor=white" alt="JWT">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
</p>

---

## Table of Contents

- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [Key Features](#key-features)
- [Technology Stack](#technology-stack)
- [Project Architecture](#project-architecture)
- [Database Design](#database-design)
- [API Endpoints](#api-endpoints)
- [Business Rules](#business-rules)
- [Authentication Flow](#authentication-flow)
- [Pagination and Filtering](#pagination-and-filtering)
- [Installation and Setup](#installation-and-setup)
- [Example Usage](#example-usage)
- [Error Handling and Validation](#error-handling-and-validation)
- [Business Value and Practical Applications](#business-value-and-practical-applications)
- [Testing](#testing)
- [Future Improvements](#future-improvements)
- [Learning Outcomes](#learning-outcomes)
- [Author](#author)
- [License](#license)

## Overview

**EventFlow API** is a backend REST API designed for organizations that need a centralized system to create and manage corporate events, maintain employee registrations, and enforce event-related business rules.

The project uses a fictional company, **Acme Corp**, as its scenario. Acme Corp organizes technical workshops, conferences, product launches, employee training sessions, and other corporate activities.

The API provides event management operations, employee registration, capacity control, duplicate-registration prevention, and database-backed record management.

## Problem Statement

Managing corporate events through spreadsheets, emails, and manual registration forms can create several problems:

- Duplicate employee registrations.
- Event overbooking.
- Inconsistent attendee records.
- Time-consuming event updates.
- Difficulty retrieving event information.
- Lack of centralized access control.

EventFlow addresses these challenges through a centralized REST API backed by PostgreSQL.

## Key Features

### Event Management

- Create new corporate events.
- Retrieve all available events.
- Retrieve individual events by ID.
- Update existing event information.
- Delete events.

### Employee Registration

- Register authenticated employees for events.
- View registrations associated with an event.
- Cancel employee registrations.
- Prevent duplicate registrations.
- Enforce maximum event capacity.
- Reject registrations for non-existent events.

### Authentication and Security

- Employee account registration and login.
- JWT-based authentication.
- Password hashing using Argon2.
- Protected API endpoints.
- User identification through authentication dependencies.

### Advanced Features

- Pagination using `skip` and `limit`.
- Event-title search.
- Date-range filtering.
- Asynchronous database operations.
- SQLAlchemy 2.0 ORM integration.
- PostgreSQL foreign-key and unique constraints.
- Row-level locking during registration to help protect event capacity.
- Automatic API documentation using Swagger UI.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| FastAPI | REST API framework |
| PostgreSQL | Relational database |
| Neon | Hosted PostgreSQL database |
| SQLAlchemy 2.0 | ORM and database operations |
| Pydantic | Data validation and serialization |
| PyJWT | JWT token generation and verification |
| pwdlib / Argon2 | Password hashing |
| Uvicorn | ASGI server |
| pytest | Automated testing |

## Project Architecture

The application follows a layered architecture that separates API routing, validation, business logic, authentication, and database operations.

```text
EventFlow-API/
│
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── db.py
│   ├── models.py
│   ├── schemas.py
│   ├── services.py
│   ├── auth.py
│   ├── dependencies.py
│   └── main.py
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_events.py
│   └── test_registrations.py
│
├── screenshots/
├── assets/
│   └── eventflow-api-banner.png
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
├── AI_USAGE.md
└── LICENSE
```

### Main Components

| File | Responsibility |
|---|---|
| `config.py` | Application configuration and environment variables |
| `db.py` | Asynchronous database engine, sessions, and base model |
| `models.py` | SQLAlchemy database models |
| `schemas.py` | Pydantic request and response schemas |
| `services.py` | Business logic and database operations |
| `auth.py` | Password hashing and JWT utilities |
| `dependencies.py` | Authentication dependencies and current-user retrieval |
| `main.py` | FastAPI application and API endpoints |

## Database Design

The application uses three primary database tables.

### 1. Users

Stores employee account information.

- `id`
- `name`
- `email`
- `hashed_password`
- `created_at`

### 2. Events

Stores corporate event information.

- `id`
- `title`
- `description`
- `date`
- `location`
- `max_capacity`
- `created_at`

### 3. Registrations

Connects employees with the events they register for.

- `id`
- `user_id`
- `event_id`
- `registered_at`

### Database Relationships

- One user can have multiple registrations.
- One event can have multiple registrations.
- Each registration belongs to one user and one event.
- A composite unique constraint on `user_id` and `event_id` prevents duplicate registrations.

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/auth/register` | Register a new employee |
| `POST` | `/auth/login` | Authenticate and receive an access token |

### Events

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/events` | Create an event |
| `GET` | `/events` | Retrieve events |
| `GET` | `/events/{event_id}` | Retrieve an event by ID |
| `PUT` | `/events/{event_id}` | Update an event |
| `DELETE` | `/events/{event_id}` | Delete an event |

### Registrations

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/events/{event_id}/registrations` | Register for an event |
| `GET` | `/events/{event_id}/registrations` | Retrieve event registrations |
| `DELETE` | `/registrations/{registration_id}` | Cancel a registration |

## Business Rules

The API enforces the following rules:

1. An employee cannot register for the same event more than once.
2. An event cannot exceed its maximum attendee capacity.
3. Employees cannot register for events that do not exist.
4. Protected operations require valid authentication.
5. Event capacity cannot be reduced below the current number of registrations.
6. Employees can cancel their own registrations.

Database constraints and transaction handling provide additional protection for data consistency.

## Authentication Flow

The application uses JWT-based authentication.

1. An employee creates an account through `/auth/register`.
2. The password is hashed using Argon2 before storage.
3. The employee logs in through `/auth/login`.
4. The application verifies the credentials and generates a JWT access token.
5. The client includes the token in the Authorization header for protected operations.

Example authorization header:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Public event retrieval does not require authentication.

## Pagination and Filtering

The events endpoint supports pagination and filtering.

**Pagination**

```http
GET /events?skip=0&limit=10
```

**Search by event title**

```http
GET /events?search=Artificial%20Intelligence
```

**Filter by date range**

```http
GET /events?date_from=2027-01-01T00:00:00&date_to=2027-12-31T23:59:59
```

Pagination helps avoid retrieving unnecessarily large numbers of records in a single request.

## Installation and Setup

### Prerequisites

- Python 3.12 or a compatible supported Python version.
- PostgreSQL database or Neon PostgreSQL account.
- Git.
- A code editor such as Visual Studio Code.

### 1. Clone the repository

Replace the placeholder with your GitHub repository URL.

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd EventFlow-API
```

### 2. Create a virtual environment

**Windows PowerShell**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and use `.env.example` as a template.

```env
DATABASE_URL=postgresql+asyncpg://username:password@host/database
SECRET_KEY=your_secure_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Replace the example values with your own database connection string and secret key.

> **Security:** Never upload your actual `.env` file or database credentials to GitHub. Keep `.env` in `.gitignore` and commit only `.env.example` with placeholder values.

### 5. Run the application

```bash
python -m uvicorn app.main:app --reload
```

The API will be available at:

- Base URL: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Example Usage

The following examples show representative request bodies. Use the Swagger UI to send them to your running API.

### Register an employee

```json
{
  "name": "Ali Khan",
  "email": "ali@example.com",
  "password": "AliPassword123"
}
```

### Login

```json
{
  "email": "ali@example.com",
  "password": "AliPassword123"
}
```

### Create an event

```json
{
  "title": "Artificial Intelligence Workshop",
  "description": "A practical workshop on AI and Machine Learning.",
  "date": "2027-01-15T10:00:00",
  "location": "UET Peshawar",
  "max_capacity": 50
}
```

### Register for an event

```http
POST /events/1/registrations
```

The authenticated employee is identified through the JWT token.

## Error Handling and Validation

The API uses Pydantic validation and appropriate HTTP error responses.

| Status Code | Meaning |
|---|---|
| `200` | Successful request |
| `201` | Resource created |
| `401` | Invalid or expired authentication credentials |
| `403` | Missing authentication credentials in the current HTTPBearer configuration |
| `404` | Requested resource not found |
| `409` | Business-rule conflict, such as duplicate registration or full capacity |
| `422` | Invalid request data |

## Business Value and Practical Applications

EventFlow can be adapted for:

- Corporate conferences and seminars.
- Employee training programs.
- University workshops.
- Technical events and hackathons.
- Product launch events.
- Internal company activities.

By centralizing event and registration management, organizations can reduce manual administrative work, improve data consistency, and manage attendee capacity more reliably.

The potential time and cost savings depend on event volume, administrative labour costs, and the amount of manual work replaced. No production savings have been measured for this project.

## Testing

The repository structure includes a pytest test layout. The test suite should cover:

- Authentication and login.
- Event creation and retrieval.
- Event updates and deletion.
- Registration creation and cancellation.
- Duplicate registration prevention.
- Capacity restrictions.
- Invalid input and error scenarios.

**Testing status:** Automated tests must be completed and successfully executed before this project can claim a fully verified test suite.

After completing the tests, run:

```bash
python -m pytest -v
```

## Future Improvements

Potential extensions include:

- Role-based access control for administrators and employees.
- Email notifications and event reminders.
- Event attendance and check-in management.
- Event cancellation notifications.
- Analytics and reporting dashboard.
- Docker containerization.
- CI/CD automation.
- Alembic database migrations.
- Rate limiting and additional security controls.
- Frontend integration.

## Learning Outcomes

This project provides practical experience with:

- REST API architecture.
- FastAPI application development.
- PostgreSQL database integration.
- Relational database modelling.
- SQLAlchemy ORM.
- Pydantic data validation.
- JWT authentication.
- Password hashing.
- Asynchronous programming.
- Database transactions and constraints.
- Pagination and filtering.
- Backend application structure.

## Author

**Muhammad Zarshan Ali**

Computer Science / Artificial Intelligence Student

### Project Information

| Item | Details |
|---|---|
| Project | EventFlow API |
| Organization Scenario | Acme Corp (fictional) |
| Backend Framework | FastAPI |
| Database | PostgreSQL |
| Language | Python |

## License

This project is licensed under the **MIT License**. See the [`LICENSE`](LICENSE) file for details.

---

<p align="center">
  Built to make corporate event management more organized, reliable, and accessible.
</p>
