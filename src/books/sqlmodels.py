from sqlmodel import SQLModel
from datetime import datetime, date
from sqlmodel import Field, Column, Relationship
from sqlalchemy.dialects import postgresql as pg
from sqlalchemy import JSON
import uuid
from typing import List, Optional
import src

class Book(SQLModel, table=True):
    __tablename__ = 'books'
    uid: uuid.UUID = Field(
        sa_column = Column(
            pg.UUID(as_uuid=True), 
            nullable=False,
            default=uuid.uuid4,
            primary_key=True
        )
    )
    bookName: str
    author: str
    publicationDate: date
    languages: list = Field(sa_column=Column(JSON))
    genre: list = Field(sa_column=Column(JSON))
    publisher: str
    pages: int
    format: str
    rating: float
    user_uid: Optional[uuid.UUID] = Field(default=None, foreign_key="users.uid")
    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now, onupdate=datetime.now))
    updated_at: datetime = Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now, onupdate=datetime.now))
    user: Optional["src.auth.sqlmodels.User"] = Relationship(back_populates="books")
    reviews: List["src.reviews.sqlmodels.Reviews"] = Relationship(back_populates="book", sa_relationship_kwargs={"lazy": "selectin"})
    

    def __repr__(self):
        return f"Book > {self.bookName} by {self.author}"