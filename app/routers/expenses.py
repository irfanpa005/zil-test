from datetime import datetime, timedelta
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, extract
from app.database import get_db
from app.models import User, Expense
from app.models.expense import ExpenseCategory
from app.schemas.expense import ExpenseCreate, ExpenseResponse
from app.auth import get_current_active_user

router = APIRouter()


# POST /expenses/ — Create Expense (requires authentication)
@router.post("/", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED, tags=["expenses"])
async def create_expense(
    expense: ExpenseCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new expense (requires authentication)"""
    # Validate user exists
    result = await db.execute(select(User).filter(User.user_id == expense.user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Amount validation is handled by Pydantic schema
    db_expense = Expense(**expense.model_dump())
    db.add(db_expense)
    await db.commit()
    await db.refresh(db_expense)
    return db_expense


# GET /expenses/{user_id} — List User's Expenses with filters
@router.get("/{user_id}", response_model=List[ExpenseResponse], tags=["expenses"])
async def get_user_expenses(
    user_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    day: Optional[str] = Query(None, description="Filter by day (YYYY-MM-DD)"),
    week: Optional[int] = Query(None, description="Week number (1-52)"),
    year: Optional[int] = Query(None, description="Year (YYYY)"),
    month: Optional[int] = Query(None, description="Month (1-12)"),
    category: Optional[ExpenseCategory] = Query(None, description="Filter by category"),
):
    """Get expenses for a user with optional filters"""
    # Validate user exists
    result = await db.execute(select(User).filter(User.user_id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Build query
    query = select(Expense).filter(Expense.user_id == user_id)
    
    # Apply filters
    if day:
        try:
            day_date = datetime.strptime(day, "%Y-%m-%d").date()
            query = query.filter(
                func.date(Expense.created_at) == day_date
            )
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid date format. Use YYYY-MM-DD"
            )
    
    if week is not None and year is not None:
        # Filter by week and year
        # Calculate ISO week start date
        # First, find the first Monday of the year
        jan1 = datetime(year, 1, 1)
        # Get the Monday of the week containing Jan 1
        days_to_monday = (jan1.weekday() - 0) % 7
        first_monday = jan1 - timedelta(days=days_to_monday)
        # Calculate the start of the requested week
        week_start = first_monday + timedelta(weeks=week - 1)
        week_end = week_start + timedelta(days=6, hours=23, minutes=59, seconds=59)
        query = query.filter(
            Expense.created_at >= week_start,
            Expense.created_at <= week_end
        )
    
    if month is not None and year is not None:
        # Filter by month and year
        query = query.filter(
            extract('year', Expense.created_at) == year,
            extract('month', Expense.created_at) == month
        )
    
    if category:
        query = query.filter(Expense.category == category)
    
    # Execute query
    result = await db.execute(query.order_by(Expense.created_at.desc()))
    expenses = result.scalars().all()
    return expenses

