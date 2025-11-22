# Expense Tracker API

A FastAPI application for tracking user expenses with SQLite database and Django-like model structure.

## Features

- User management (CRUD operations)
- Expense management (CRUD operations)
- SQLite database with SQLAlchemy ORM
- Django-like model folder structure
- Validation for expense amounts (> 0)
- Category enum (Food, Transport, Entertainment, Utilities, Other)

## Project Structure

```
ziltest/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── database.py          # Database configuration
│   ├── models/              # Django-like models folder
│   │   ├── __init__.py
│   │   ├── user.py          # User model
│   │   └── expense.py       # Expense model
│   └── schemas/             # Pydantic schemas
│       ├── __init__.py
│       ├── user.py
│       └── expense.py
├── requirements.txt
└── README.md
```

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Models

### User
- `user_id` (PK, int, auto-increment)
- `username` (str, unique, required)
- `salary` (float, default 0.0)

### Expense
- `expense_id` (PK, int, auto-increment)
- `user_id` (FK → User)
- `name` (str, required)
- `amount` (float, > 0, required)
- `category` (Enum: Food/Transport/Entertainment/Utilities/Other)
- `created_at` (datetime, auto)

## API Endpoints

### Users
- `POST /users/` - Create a new user
- `GET /users/` - Get all users
- `GET /users/{user_id}` - Get a specific user
- `PUT /users/{user_id}` - Update a user
- `DELETE /users/{user_id}` - Delete a user

### Expenses
- `POST /expenses/` - Create a new expense
- `GET /expenses/` - Get all expenses
- `GET /expenses/{expense_id}` - Get a specific expense
- `GET /users/{user_id}/expenses/` - Get all expenses for a user
- `PUT /expenses/{expense_id}` - Update an expense
- `DELETE /expenses/{expense_id}` - Delete an expense

## Validation

- Expense amount must be greater than 0
- Username must be unique
- Category must be one of the allowed enum values
- User must exist before creating an expense

