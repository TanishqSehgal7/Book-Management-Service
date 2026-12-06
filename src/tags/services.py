from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from src.auth.service import AuthService
from src.books.service import BookService
from src.tags.models import ProgressTags
from src.tags.sqlmodels import TagsOnBookByUser

auth_service = AuthService()
book_service = BookService()


class TagService:

    async def add_new_tag_to_book_by_user(self, user_email: str, book_uid: str, tag_name: str, session: AsyncSession):
        try:
            isNewEntry = False
            user = await auth_service.get_user_by_email(user_email, session)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"User not found with email: {user_email}",
                )

            book = await book_service.get_book_by_id(book_uid, session)
            if not book:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Book not found with id: {book_uid}",
                )

            try:
                progress_tag = ProgressTags(tag_name.strip())
            except ValueError:
                allowed = [tag.value for tag in ProgressTags]
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid tag. Allowed values: {allowed}",
                )
            statement = select(TagsOnBookByUser).where(
                TagsOnBookByUser.user_id == user.uid,
                TagsOnBookByUser.book_id == book.uid,
            )
            result = await session.execute(statement)
            tag_entry = result.scalars().first()

            if tag_entry is None:
                tag_entry = TagsOnBookByUser(
                    user_id=user.uid,
                    book_id=book.uid,
                    tag=progress_tag.value,
                    tag_added_at=datetime.now(),
                    tag_updated_at=datetime.now(),
                )
                session.add(tag_entry)
                isNewEntry = True
            else:
                # assign new tag value to the existing tag entry and update the updated_at timestamp
                tag_entry.tag = progress_tag.value
                tag_entry.tag_updated_at = datetime.now()
                session.add(tag_entry)

            await session.commit()
            await session.refresh(tag_entry)
            return tag_entry, isNewEntry

        except HTTPException:
            raise
        except Exception as e:
            print(f"Error adding tag: {e}")
            await session.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Internal Server Error. Something went wrong.",
            )

    async def remove_tag_from_book_by_user(self, user_email: str, book_uid: str, session: AsyncSession):
        try:
            user = await auth_service.get_user_by_email(user_email, session)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"User not found with email: {user_email}",
                )

            book = await book_service.get_book_by_id(book_uid, session)
            if not book:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Book not found with id: {book_uid}",
                )

            statement = select(TagsOnBookByUser).where(
                TagsOnBookByUser.user_id == user.uid,
                TagsOnBookByUser.book_id == book.uid,
            )
            result = await session.execute(statement)
            tag_entry = result.scalars().first()

            if tag_entry is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"No tags found for the book with id: {book_uid} for the user with email: {user_email}",
                )

            if tag_entry.tag is not None or tag_entry.tag != "":
                tag_entry.tag = ""
                tag_entry.tag_updated_at = datetime.now()
                await session.commit()
                await session.refresh(tag_entry)
            elif tag_entry.tag is None or tag_entry.tag == "":
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Tag not found for the book with id: {book_uid} for the user with email: {user_email}",
                )
            return tag_entry

        except HTTPException:
            raise
        except Exception as e:
            print(f"Error removing tag: {e}")
            await session.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Internal Server Error. Something went wrong.",
            )