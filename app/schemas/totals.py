from pydantic import BaseModel
from typing import Dict
from app.models.expense import ExpenseCategory


class CategoryBreakdown(BaseModel):
    category: str
    total: float


class TotalsResponse(BaseModel):
    total_expense: float
    total_salary: float
    remaining_amount: float
    category_breakdown: Dict[str, float]

