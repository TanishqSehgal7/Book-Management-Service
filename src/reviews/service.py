from sqlmodel import select, desc

from src.reviews.sqlmodels import Reviews
from src.auth.service import AuthService
from src.books.service import BookService
from sqlalchemy.ext.asyncio import AsyncSession
from src.reviews.models import ReviewCreateModel
from fastapi.exceptions import HTTPException
from fastapi import status

book_service = BookService()
auth_service = AuthService()

class ReviewService:

    async def add_review_to_book(self, user_email:str, book_uid: str, review_data:ReviewCreateModel,session : AsyncSession):
        try:
            user = await auth_service.get_user_by_email(user_email, session)
            if not user:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User not found with email: {user_email}")
            book = await book_service.get_book_by_id(book_uid, session)
            if not book:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Book not found with id: {book_uid}")

            review_data = review_data.model_dump()

            new_review = Reviews(**review_data)
            new_review.user = user
            new_review.book = book
            session.add(new_review)
            await session.commit()
            await session.refresh(new_review)
            return new_review

        except Exception as e:
            print(f"Error adding review: {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal Server Error. Something went wrong.")


    async def get_reviews_by_book_id(self, book_uid: str, session: AsyncSession):
        try:
            book = await book_service.get_book_by_id(book_uid, session)
            if not book:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Book not found with id: {book_uid}")
            statement = select(Reviews).where(Reviews.book_id == book_uid).order_by(desc(Reviews.created_at))
            results = await session.execute(statement)
            reviews = results.scalars().all()
            return reviews
        except Exception as e:
            print(f"Error fetching reviews: {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal Server Error. Something went wrong.")