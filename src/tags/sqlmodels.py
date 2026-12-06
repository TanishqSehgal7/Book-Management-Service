import uuid
from sqlmodel import Column, Field, Relationship, SQLModel
from sqlalchemy.dialects import postgresql as pg
from datetime import datetime
from typing import List

class TagsOnBookByUser(SQLModel, table=True):
    __tablename__ = "tags_on_books_by_user"
    tag_entry_uid: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID(as_uuid=True),
            nullable=False,
            default=uuid.uuid4,
            primary_key=True
        )
    )
    user_id: uuid.UUID = Field(default=None, foreign_key="users.uid")
    book_id: uuid.UUID = Field(default=None, foreign_key="books.uid")
    # tags: List[str] = Field(
    #     default_factory=list,
    #     sa_column=Column(pg.JSONB, nullable=False)
    # )
    tag: str = Field(sa_column=Column(pg.VARCHAR(), nullable=False))
    tag_added_at: datetime = Field(
        sa_column=Column(
            pg.TIMESTAMP, 
            default=datetime.now, 
            onupdate=datetime.now
        )
    )
    tag_updated_at: datetime = Field(
        sa_column=Column(
            pg.TIMESTAMP, 
            default=datetime.now,
            onupdate=datetime.now
        )
    )