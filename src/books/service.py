from sqlalchemy.ext.asyncio import AsyncSession #importing AsyncSession for async database operations
from src.books.sqlmodels import Book
from src.books.models import BookCreateModel, BookUpdateModel
from sqlmodel import select, desc
from datetime import datetime
import uuid
from src.errors_exceptions import BookNotFoundException

class BookService:
    
    async def get_all_books(self, session: AsyncSession):
        statement = select(Book).order_by(desc(Book.created_at))
        results = await session.execute(statement)
        books = results.scalars().all()
        return books

    async def get_book_by_id(self, book_uid: uuid.UUID, session: AsyncSession):
        statement = select(Book).where(Book.uid == book_uid)
        results = await session.execute(statement)
        book = results.scalar_one_or_none()
        if book is None:
            raise BookNotFoundException
        return book

    async def get_user_books(self, user_uid: str, session: AsyncSession):
        statement = select(Book).where(Book.user_uid == user_uid).order_by(desc(Book.created_at))
        results = await session.execute(statement)
        books = results.scalars().all()
        return books

    async def create_book(self, book_data: BookCreateModel, user_uid: str, session: AsyncSession):
        bookToBeCreated = Book(**book_data.model_dump()) #unpacking the book data into Book SQLModel
        bookToBeCreated.publicationDate = datetime.strptime(str(book_data.publicationDate), "%Y-%m-%d").date()
        bookToBeCreated.user_uid = user_uid
        session.add(bookToBeCreated)
        await session.commit()
        await session.refresh(bookToBeCreated) #refreshing to get the latest state from DB
        return bookToBeCreated

    async def update_book(self, book_uid: uuid.UUID, update_data: BookUpdateModel, session: AsyncSession) -> Book:
        bookToBeUpdated = await self.get_book_by_id(book_uid, session)
        if not bookToBeUpdated:
            return None
        updat_data_dict = update_data.model_dump()
        for key, value in updat_data_dict.items():
            setattr(bookToBeUpdated, key, value)
        session.add(bookToBeUpdated)
        await session.commit()
        await session.refresh(bookToBeUpdated)
        return bookToBeUpdated            

    async def delete_book(self, book_uid: uuid.UUID, session: AsyncSession) -> None:
        bookToBeDeleted = await self.get_book_by_id(book_uid, session)
        if not bookToBeDeleted:
            return None
        await session.delete(bookToBeDeleted)
        await session.commit()
        return bookToBeDeleted

    



    