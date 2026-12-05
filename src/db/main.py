from sqlmodel import create_engine, text, SQLModel
from sqlalchemy.ext.asyncio import AsyncEngine 
#AsyncEngine is the core connection object from SQLAlchemy. AsyncEngine allows the application to handle multiple concurrent 
#requests efficiently by performing non-blocking database operations, which is critical for high performance and scalability
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from typing import AsyncGenerator
from src.config import Config
from src.auth.sqlmodels import User
from src.books.sqlmodels import Book
from src.reviews.sqlmodels import Reviews

URL = ""
try:
    import os
    if os.environ.get("DOCKER").lower() == "true":
        URL = Config.DOCKER_DATABASE_URL
    else:
        URL = Config.DATABASE_URL
except Exception as e:
    print(f"Error determining database URL: {e}")
    URL = Config.DATABASE_URL  # Fallback to default if error occurs
engine = AsyncEngine(
    create_engine(
    url = URL,
    echo = True
))

# create database connection using the DATABASE_URL from config.py
async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all) #create tables based on the defined SQLModel metadata
        # You can also add initial data seeding here if required
    print("Table created successfully")


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    Session = sessionmaker(
        bind = engine, 
        class_=AsyncSession, 
        expire_on_commit=False
    )
    async with Session() as session:
        yield session
        # The yield statement allows the function to provide a session to the caller and then resume after the caller is done,
        # ensuring proper resource management and cleanup