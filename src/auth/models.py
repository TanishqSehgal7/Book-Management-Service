from typing import List

from pydantic import BaseModel, Field
import uuid
import datetime
from src.books.models import Book
from src.reviews.models import ReviewModel

class UserSignUpModel(BaseModel):
    first_name: str = Field(max_length=20)
    last_name: str = Field(max_length=20)
    username: str = Field(max_length=20)
    email: str = Field(max_length=20)
    password: str = Field(min_length=8, max_length=20)
    role: str = Field(max_length=20)

class UserLoginModel(BaseModel):
    email: str = Field(max_length=20)
    password: str = Field(min_length=8, max_length=20, description="Password must be between 8 and 20 characters long")


class UserSignUpResponseModel(BaseModel):
    uid: uuid.UUID
    email: str
    first_name: str
    last_name: str
    is_verified: bool
    created_at: datetime.datetime
    updated_at: datetime.datetime
    role: str
    books: List[Book] = Field(default_factory=list)

class UserLoginResponseModel(BaseModel):
    access_token: str
    refresh_token: str


class UserBooksModel(BaseModel):
    books: List[Book] = Field(default_factory=list)
    reviews: list[ReviewModel] = []

