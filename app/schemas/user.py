from pydantic import BaseModel, Field
from typing import Optional


class UserCreate(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=6, max_length=72)  # Minimum 6 characters, max 72 bytes (bcrypt limit)
    salary: Optional[float] = Field(default=0.0, ge=0.0)


class UserResponse(BaseModel):
    user_id: int
    username: str
    salary: float

    class Config:
        from_attributes = True

