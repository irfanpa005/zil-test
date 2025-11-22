from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models import User, Expense
from app.schemas.totals import TotalsResponse
from app.auth import get_current_active_user

router = APIRouter()


# GET /totals/{user_id} — Budget Summary
@router.get("/{user_id}", response_model=TotalsResponse, tags=["totals"])
async def get_totals(
    user_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get budget summary for a user"""
    # Validate user exists
    result = await db.execute(select(User).filter(User.user_id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get total expense
    result = await db.execute(
        select(func.sum(Expense.amount)).filter(Expense.user_id == user_id)
    )
    total_expense = result.scalar() or 0.0
    
    # Get category breakdown
    result = await db.execute(
        select(
            Expense.category,
            func.sum(Expense.amount).label('total')
        ).filter(Expense.user_id == user_id)
        .group_by(Expense.category)
    )
    category_breakdown = {row.category.value: float(row.total) for row in result.all()}
    
    # Calculate remaining amount
    total_salary = user.salary or 0.0
    remaining_amount = total_salary - total_expense
    
    return TotalsResponse(
        total_expense=float(total_expense),
        total_salary=float(total_salary),
        remaining_amount=float(remaining_amount),
        category_breakdown=category_breakdown
    )

