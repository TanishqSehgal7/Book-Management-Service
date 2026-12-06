from fastapi import FastAPI, status, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict
from fastapi.responses import JSONResponse
from src.books.book_data import books
from src.books.routes import book_router
from contextlib import asynccontextmanager
from src.db.main import init_db
from src.auth.routes import auth_router
from src.reviews.routes import review_router
from src.tags.routes import tag_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions
    print("Starting up the Server...")
    await init_db()
    yield # separator for startup and shutdown
    # Shutdown actions
    print("Shutting down the Server...")

version = "v1"

app = FastAPI(
    version="1.0.0",
    title="Book Management API",
    description="API for managing a collection of books",
    lifespan=lifespan
)  # app initialization
app.include_router(book_router, prefix=f"/api/{version}/books")  # including book router with prefix
app.include_router(auth_router, prefix=f"/api/{version}/auth")  # including auth router with prefix
app.include_router(review_router, prefix=f"/api/{version}/reviews")  # including review router with prefix
app.include_router(tag_router, prefix=f"/api/{version}/tags")  # including tag router with prefix   
#NOTES
# SQLAlchemy -> ORM (Object Relational Mapping) tool for database interactions (maps objects to database tables) and provides high level SQL language
# SQLModel -> Pydantic models for defining database schema and data validation

# FastAPI gives us an options to handle lifetime events of the application using event handlers.



