from datetime import datetime
from typing import Optional
import uuid
from sqlmodel import Column, Field, Relationship, SQLModel
from sqlalchemy.dialects import postgresql as pg
import src
from src.books import sqlmodels


class Reviews(SQLModel, table=True):
    __tablename__ = 'reviews'
    uid: uuid.UUID = Field(
        sa_column= Column(
            pg.UUID(as_uuid=True),
            nullable=False,
            default=uuid.uuid4,
            primary_key=True    
        )
    )
    rating : int = Field(lt=5)
    review_text : str = Field(sa_column=Column(pg.VARCHAR(), nullable=False))
    user_id : uuid.UUID = Field(default=None, foreign_key="users.uid")
    book_id : uuid.UUID = Field(default=None, foreign_key="books.uid")
    created_at : datetime = Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now, onupdate=datetime.now))
    updated_at : datetime = Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now, onupdate=datetime.now))
    user : Optional["src.auth.sqlmodels.User"] = Relationship(back_populates="reviews")
    book : Optional["src.books.sqlmodels.Book"] = Relationship(back_populates="reviews")

    def __repr__(self):
        return f"Rating > {self.rating} and Review > {self.review_text} \n  -> by {self.user_id} for {self.book_id}"