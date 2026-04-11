from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import logging
import os

DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql+asyncpg://postgres:postgres@localhost:5432/inference_db"
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

engine = create_async_engine(
    DATABASE_URL,
    pool_size=10,
    echo=False,
    max_overflow=20,
    pool_recycle=1800,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

Base = declarative_base()

async def get_db():
    db = AsyncSessionLocal()
    try:
        yield db
    finally:
        await db.close()

SYNC_DATABASE_URL = os.getenv(
    "SYNC_DATABASE_URL", 
    "postgresql://postgres:postgres@localhost:5432/inference_db"
)

sync_engine = create_engine(SYNC_DATABASE_URL, pool_size=5, max_overflow=10)
SyncSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=sync_engine)


