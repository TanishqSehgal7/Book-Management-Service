from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from starlette import status
from src.auth.dependencies import get_current_user
from src.books.service import BookService
from src.db.main import get_session
from src.reviews.models import ReviewCreateModel
from src.reviews.service import ReviewService
from sqlalchemy.ext.asyncio import AsyncSession

review_router = APIRouter()
review_service = ReviewService()
book_service = BookService()

@review_router.post("/book/{book_uid}")
async def add_review_to_book(
    book_uid: str, review_data: ReviewCreateModel, current_user=Depends(get_current_user),
    session: AsyncSession = Depends(get_session)):    
    book_to_be_reviewed = await book_service.get_book_by_id(book_uid, session)
    try:
        if not book_to_be_reviewed:
            return JSONResponse(content={"message": f"Book not found with id: {book_uid}"}, status_code=status.HTTP_404_NOT_FOUND)
        else:
            print(f"Book found for review:\n {book_to_be_reviewed}")  # Debugging statement
            new_review = await review_service.add_review_to_book(
                user_email=current_user.email,
                book_uid=book_uid,
                review_data=review_data,
                session=session
            )
            return JSONResponse(content={"message": "Review added successfully!", "data": new_review.model_dump(mode='json')}, status_code=status.HTTP_201_CREATED)
    except Exception as e:
        print(f"Error adding review: {e}")  # Debugging statement
        return JSONResponse(content={"message": "Internal Server Error. Something went wrong."}, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
    return JSONResponse(content={"message": f"Could Not Add Review for the book {book_to_be_reviewed.bookName} by the user {current_user.email}", "data": new_review.model_dump(mode='json')}, status_code=status.HTTP_201_CREATED)