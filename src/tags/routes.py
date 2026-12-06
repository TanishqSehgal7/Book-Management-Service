from fastapi import APIRouter, Depends, status, HTTPException
from fastapi.responses import JSONResponse

from src.auth.dependencies import AccessTokenBearer
from src.books.service import BookService
from src.db.main import get_session
from src.tags.models import ProgressTags, TagCreateResponseModel, TagUpdateResponseModel
from src.tags.services import TagService
from sqlalchemy.ext.asyncio import AsyncSession
import uuid

tag_router = APIRouter()
access_token_bearer = AccessTokenBearer()
tag_service = TagService()
book_service = BookService()


@tag_router.put("/books/{book_uid}/tags")
async def add_tag_to_book_by_user(book_uid: str,tag_name: str, token_details = Depends(access_token_bearer), session = Depends(get_session)):
    user_uid = token_details.get("user")['uid'] if token_details.get("user") else None
    if not user_uid:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User UID not found in token")
    else:
        book = await book_service.get_book_by_id(book_uid, session)
        if not book:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Book not found with id: {book_uid}")
        else:
            tag_entry, isNewEntry = await tag_service.add_new_tag_to_book_by_user(user_email=token_details.get("user")['email'],
                                                          book_uid=book_uid,
                                                          tag_name=tag_name,
                                                          session=session)
            if isNewEntry:
                response = TagCreateResponseModel(
                                message="Tag added successfully!",
                                data=tag_entry.model_dump(mode='json')
                            ).model_dump(mode='json')
                return JSONResponse(content=response, status_code=status.HTTP_201_CREATED)
            else:
                response = TagUpdateResponseModel(
                                message="Tags updated successfully!",
                                data=tag_entry.model_dump(mode='json')
                            ).model_dump(mode='json')
                return JSONResponse(content=response, status_code=status.HTTP_200_OK)


@tag_router.patch("/books/{book_uid}/tags/removetag", response_model=TagUpdateResponseModel, status_code=200)
async def remove_tag_from_book_by_user(book_uid: str, token_details = Depends(access_token_bearer), session = Depends(get_session)):
    user_uid = token_details.get("user")['uid'] if token_details.get("user") else None
    if not user_uid:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User UID not found in token")
    else:
        book = await book_service.get_book_by_id(book_uid, session)
        if not book:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Book not found with id: {book_uid}")
        else:
            tag_entry = await tag_service.remove_tag_from_book_by_user(user_email=token_details.get("user")['email'],
                                                          book_uid=book_uid,
                                                          session=session)
            response = TagUpdateResponseModel(
                            message="Tag removed successfully!",
                            data=tag_entry.model_dump(mode='json')
                        ).model_dump(mode='json')
            return JSONResponse(content=response, status_code=status.HTTP_200_OK)