from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from passlib.handlers.bcrypt import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models import User

# Configure bcrypt handler to not raise errors on truncation
# This prevents errors during backend detection
bcrypt_handler = bcrypt.using(truncate_error=False)

# Password hashing context
# Configure bcrypt to silently truncate passwords > 72 bytes
# We handle truncation explicitly before hashing to avoid any issues
pwd_context = CryptContext(schemes=[bcrypt_handler], deprecated="auto")

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# JWT settings
SECRET_KEY = "your-secret-key-change-this-in-production"  # Change this in production!
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def _truncate_password(password: str, max_bytes: int = 72) -> str:
    """Truncate password to fit within max_bytes when encoded as UTF-8"""
    # Check if password already fits
    if len(password.encode('utf-8')) <= max_bytes:
        return password
    
    # Truncate character by character until it fits
    truncated = password
    while len(truncated.encode('utf-8')) > max_bytes:
        truncated = truncated[:-1]
        if not truncated:  # Safety check
            return ""
    
    return truncated


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash (bcrypt limit is 72 bytes, so truncate if necessary)"""
    # Bcrypt has a 72-byte limit, so truncate password if it's longer (same as in get_password_hash)
    truncated_password = _truncate_password(plain_password, max_bytes=72)
    return pwd_context.verify(truncated_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password (bcrypt limit is 72 bytes, so truncate if necessary)"""
    # Bcrypt has a 72-byte limit, so truncate password if it's longer
    truncated_password = _truncate_password(password, max_bytes=72)
    return pwd_context.hash(truncated_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create a JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Get the current authenticated user from JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    result = await db.execute(select(User).filter(User.username == username))
    user = result.scalar_one_or_none()
    if user is None:
        raise credentials_exception
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get the current active user"""
    return current_user

