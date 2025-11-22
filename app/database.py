from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# SQLite database URL with aiosqlite
SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///./expense_tracker.db"

# Create async engine
engine = create_async_engine(
    SQLALCHEMY_DATABASE_URL, echo=True, future=True
)

# Create AsyncSessionLocal class
AsyncSessionLocal = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

# Create Base class for models
Base = declarative_base()


# Dependency to get DB session
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise

