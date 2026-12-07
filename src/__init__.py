from fastapi import FastAPI, status
from src.books.book_data import books
from src.books.routes import book_router
from contextlib import asynccontextmanager
from src.db.main import init_db
from src.auth.routes import auth_router
from src.reviews.routes import review_router
from src.tags.routes import tag_router
from .errors_exceptions import (
    CannotAddReviewException,
    create_exception_handler,
    AccessTokeRequriedException,
    UserNotFoundException,
    UserAlreadyExistsException,
    TagNotFoundException,
    TagAlreadyExistsException,
    RevokedTokenException,
    RefreshTokenRequiredException,
    InvalidTokenException,
    InvalidCredentialsException,
    InternalServerErrorException,
    InsufficientPermissionsException,
    BookNotFoundException
)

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

app.add_exception_handler(AccessTokeRequriedException, create_exception_handler(status.HTTP_401_UNAUTHORIZED, "Access token is required."))  
app.add_exception_handler(UserNotFoundException, create_exception_handler(status.HTTP_404_NOT_FOUND, "User not found."))  
app.add_exception_handler(UserAlreadyExistsException, create_exception_handler(status.HTTP_409_CONFLICT, "User already exists with the provided email."))  
app.add_exception_handler(TagNotFoundException, create_exception_handler(status.HTTP_404_NOT_FOUND, "Tag not found in allowed tags list."))  
app.add_exception_handler(TagAlreadyExistsException, create_exception_handler(status.HTTP_409_CONFLICT, "Tag already exists."))  
app.add_exception_handler(RevokedTokenException, create_exception_handler(status.HTTP_401_UNAUTHORIZED, "Token has been revoked."))  
app.add_exception_handler(RefreshTokenRequiredException, create_exception_handler(status.HTTP_401_UNAUTHORIZED, "Refresh token is required."))  
app.add_exception_handler(InvalidTokenException, create_exception_handler(status.HTTP_401_UNAUTHORIZED, "Invalid token."))  
app.add_exception_handler(InvalidCredentialsException, create_exception_handler(status.HTTP_401_UNAUTHORIZED, "Invalid credentials."))  
app.add_exception_handler(InternalServerErrorException, create_exception_handler(status.HTTP_500_INTERNAL_SERVER_ERROR, "Internal server error."))  
app.add_exception_handler(InsufficientPermissionsException, create_exception_handler(status.HTTP_403_FORBIDDEN, "Insufficient permissions."))  
app.add_exception_handler(BookNotFoundException, create_exception_handler(status.HTTP_404_NOT_FOUND, "Book not found."))  
app.add_exception_handler(CannotAddReviewException, create_exception_handler(status.HTTP_500_INTERNAL_SERVER_ERROR, "Cannot add review for the book."))

app.include_router(book_router, prefix=f"/api/{version}/books")  # including book router with prefix
app.include_router(auth_router, prefix=f"/api/{version}/auth")  # including auth router with prefix
app.include_router(review_router, prefix=f"/api/{version}/reviews")  # including review router with prefix
app.include_router(tag_router, prefix=f"/api/{version}/tags")  # including tag router with prefix   
#NOTES
# SQLAlchemy -> ORM (Object Relational Mapping) tool for database interactions (maps objects to database tables) and provides high level SQL language
# SQLModel -> Pydantic models for defining database schema and data validation

# FastAPI gives us an options to handle lifetime events of the application using event handlers.



