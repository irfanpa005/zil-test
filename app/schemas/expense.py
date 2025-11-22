from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from app.models.expense import ExpenseCategory as ExpenseCategoryEnum


class ExpenseCreate(BaseModel):
    user_id: int
    name: str = Field(..., min_length=1)
    amount: float = Field(..., gt=0.0, description="Amount must be greater than 0")
    category: ExpenseCategoryEnum

    @field_validator('amount')
    @classmethod
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError('Amount must be greater than 0')
        return v


class ExpenseResponse(BaseModel):
    expense_id: int
    user_id: int
    name: str
    amount: float
    category: ExpenseCategoryEnum
    created_at: datetime

    class Config:
        from_attributes = True

