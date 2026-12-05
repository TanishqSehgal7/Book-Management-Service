from datetime import datetime
import uuid
from sqlmodel import SQLModel, Field, Column, Relationship, String
from sqlalchemy.dialects import postgresql as pg
from typing import Optional, List
import src


class User(SQLModel, table=True):
    __tablename__ = 'users'
    uid: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID(as_uuid=True),
            primary_key=True,
            default=uuid.uuid4,
            nullable=False
        )
    )
    username: str
    email: str
    first_name: str
    last_name: str
    role: str = Field(sa_column=Column(pg.VARCHAR(), 
                                       nullable=False,
                                       server_default="user"))
    is_verified: bool = Field(default=False)
    password: str = Field(
        exclude=False,
        sa_column=Column(
            "password_hash",
            String(255),
            nullable=False
        ))
    created_at: datetime = Field(
        sa_column=Column(
            pg.TIMESTAMP,
            default=datetime.now, 
            onupdate=datetime.now
        ))
    updated_at: datetime = Field(
        sa_column=Column(
            pg.TIMESTAMP,
            default=datetime.now,
            onupdate=datetime.now
        ))
    books: List["src.books.sqlmodels.Book"] = Relationship(back_populates="user", sa_relationship_kwargs={"lazy": "selectin"})
    reviews: List["src.reviews.sqlmodels.Reviews"] = Relationship(back_populates="user", sa_relationship_kwargs={"lazy": "selectin"})

    def __repr__(self):
        return f"User > {self.username} ({self.email})"