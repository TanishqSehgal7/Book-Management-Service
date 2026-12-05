from pydantic import BaseModel
import uuid
import datetime

from src.reviews.models import ReviewModel

class Book(BaseModel):
    id: uuid.UUID
    bookName: str
    author: str
    publicationDate: str
    languages: list
    genre: list
    publisher: str
    pages: int
    format: str
    rating: float
    created_at: datetime.datetime
    updated_at: datetime.datetime

class BookCreateModel(BaseModel):
    bookName: str
    author: str
    publicationDate: datetime.date
    languages: list
    genre: list
    publisher: str
    pages: int
    format: str
    rating: float
    created_at: datetime.datetime


class BookUpdateModel(BaseModel):
    bookName: str
    author: str
    languages: list
    genre: list
    publisher: str
    pages: int
    format: str
    rating: float

class BookDetailModel(BaseModel):
    reviews: list[ReviewModel] = []