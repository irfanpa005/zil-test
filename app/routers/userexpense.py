from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models import User
from app.schemas.user import UserCreate, UserResponse
from app.auth import get_password_hash

router = APIRouter()


# POST /users/ — Create User
@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED, tags=["users"])
async def create_user(
    user: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new user"""
    # Check if username already exists
    result = await db.execute(select(User).filter(User.username == user.username))
    existing_user = result.scalar_one_or_none()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists"
        )
    
    # Hash password and create user
    hashed_password = get_password_hash(user.password)
    db_user = User(
        username=user.username,
        password=hashed_password,
        salary=user.salary or 0.0
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    
    # Return user without password
    return UserResponse(
        user_id=db_user.user_id,
        username=db_user.username,
        salary=db_user.salary
    )
