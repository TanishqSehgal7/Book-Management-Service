from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.responses import JSONResponse
from src.auth.dependencies import AccessTokenBearer, RoleChecker
from src.books.models import Book, BookUpdateModel, BookCreateModel, BookDetailModel
from src.books.book_data import books
from src.books.service import BookService
from src.db.main import get_session
from typing import List
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from src.reviews.service import ReviewService
import logging

book_router = APIRouter()
book_service = BookService()
review_service = ReviewService()
access_token_bearer = AccessTokenBearer()
roleChecker = RoleChecker(allowed_role=["admin", "user"])


# @book_router.get("/getBooks",response_model=List[Book], status_code=status.HTTP_200_OK, dependencies=[Depends(roleChecker)])
# async def get_books(session: AsyncSession = Depends(get_session), token_details: dict = Depends(access_token_bearer)) -> dict:
#     print(f"User details from token: {token_details}")  # Debugging statement
#     books = await book_service.get_all_books(session)
#     return JSONResponse(content={"message": "Books fetched successfully", "data": [book.model_dump(mode='json') for book in books]}, status_code=status.HTTP_200_OK)

@book_router.get("/getBooks",response_model=List[Book], status_code=status.HTTP_200_OK, dependencies=[Depends(roleChecker)])
async def get_books_by_user(session: AsyncSession = Depends(get_session), token_details: dict
    = Depends(access_token_bearer)) -> dict:
    print(f"User details from token: {token_details}")  # Debugging statement
    user_uid = token_details.get("user")['uid'] if token_details.get("user") else None
    if not user_uid:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User UID not found in token")
    else:
        books = await book_service.get_user_books(user_uid, session)
        return JSONResponse(content={"message": "Books fetched successfully", "data": [book.model_dump(mode='json') for book in books]}, status_code=status.HTTP_200_OK)

@book_router.post("/createBook", status_code=status.HTTP_201_CREATED, dependencies=[Depends(roleChecker)])
async def create_book(book:BookCreateModel, session: AsyncSession = Depends(get_session), token_details: dict = Depends(access_token_bearer)) -> dict:
    print(f"User details from token: {token_details}")  # Debugging statement
    user_uid = token_details.get("user")['uid'] if token_details.get("user") else None
    if not user_uid:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User UID not found in token")
    else:
        new_book = await book_service.create_book(book, user_uid, session)
        return JSONResponse(content={"message": "Book created successfully", "data": new_book.model_dump(mode='json')}, status_code=status.HTTP_201_CREATED)


@book_router.get("/{book_uid}", status_code=status.HTTP_200_OK, response_model=BookDetailModel, dependencies=[Depends(roleChecker)])
async def get_book_by_id(book_uid: uuid.UUID, session: AsyncSession = Depends(get_session), token_details: dict = Depends(access_token_bearer)) -> dict:
    logging.info(f"User details from token: {token_details}")  # Debugging statement
    book = await book_service.get_book_by_id(book_uid, session)
    logging.info(f"Book fetched successfully: {book}")  # Debugging statement   
    reviews = await review_service.get_reviews_by_book_id(book_uid, session)
    logging.info(f"Reviews fetched successfully for book {book_uid}: {reviews}")  # Debugging statement
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Book not found with id: {book_uid}")
    return JSONResponse(
        content={"message": "Book fetched successfully", 
                 "data": book.model_dump(mode='json'), 
                 "reviews": [review.model_dump(mode='json') for review in reviews]}, status_code=status.HTTP_200_OK)     


@book_router.delete("/{book_uid}", status_code=status.HTTP_200_OK, dependencies=[Depends(roleChecker)])
async def delete_book_by_id(book_uid: uuid.UUID, session: AsyncSession = Depends(get_session), token_details: dict = Depends(access_token_bearer)) -> dict:
    print(f"User details from token: {token_details}")  # Debugging statement
    bookToBeDeleted = await book_service.get_book_by_id(book_uid, session)
    if not bookToBeDeleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Book not found with id: {book_uid}")
    await book_service.delete_book(book_uid, session)
    return JSONResponse(content={"message": "Book deleted successfully"}, status_code=status.HTTP_200_OK)


@book_router.patch("/{book_uid}", status_code=status.HTTP_200_OK, dependencies=[Depends(roleChecker)])
async def update_book(book_uid: uuid.UUID, bookUpdateData: BookUpdateModel, session: AsyncSession = Depends(get_session), token_details: dict = Depends(access_token_bearer)) -> dict:
    print(f"User details from token: {token_details}")  # Debugging statement
    bookToBeUpdated = await book_service.get_book_by_id(book_uid, session)
    if not bookToBeUpdated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Book not found with id: {book_uid}")
    bookToBeUpdated = await book_service.update_book(book_uid, bookUpdateData, session)
    return JSONResponse(content={"message": "Book updated successfully", "data": bookToBeUpdated}, status_code=status.HTTP_200_OK)