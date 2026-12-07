from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from src.auth.service import AuthService
from src.books.service import BookService
from src.errors_exceptions import InvalidTagsException, TagAlreadyExistsException, InternalServerErrorException, TagNotFoundException
from src.tags.models import ProgressTags
from src.tags.sqlmodels import TagsOnBookByUser

auth_service = AuthService()
book_service = BookService()


class TagService:

    async def add_new_tag_to_book_by_user(self, user_email: str, book_uid: str, tag_name: str, session: AsyncSession):
        try:
            isNewEntry = False
            user = await auth_service.get_user_by_email(user_email, session)
            book = await book_service.get_book_by_id(book_uid, session)
            
            try:
                progress_tag = ProgressTags(tag_name.strip())
            except ValueError:
                allowed = [tag.value for tag in ProgressTags]
                raise InvalidTagsException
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
                if tag_entry.tag != progress_tag.value or tag_entry.tag is None or tag_entry.tag == "":
                    tag_entry.tag = progress_tag.value
                    tag_entry.tag_updated_at = datetime.now()
                    session.add(tag_entry)
                elif tag_entry.tag == progress_tag.value:
                    raise TagAlreadyExistsException

            await session.commit()
            await session.refresh(tag_entry)
            return tag_entry, isNewEntry
        except Exception as e:
            print(f"Error adding tag: {e}")
            await session.rollback()
            raise InternalServerErrorException

    async def remove_tag_from_book_by_user(self, user_email: str, book_uid: str, session: AsyncSession):
        try:
            user = await auth_service.get_user_by_email(user_email, session)
            book = await book_service.get_book_by_id(book_uid, session)

            statement = select(TagsOnBookByUser).where(
                TagsOnBookByUser.user_id == user.uid,
                TagsOnBookByUser.book_id == book.uid,
            )
            result = await session.execute(statement)
            tag_entry = result.scalars().first()

            if tag_entry is None:
                raise TagNotFoundException

            if tag_entry.tag is not None or tag_entry.tag != "":
                tag_entry.tag = ""
                tag_entry.tag_updated_at = datetime.now()
                await session.commit()
                await session.refresh(tag_entry)
            elif tag_entry.tag is None or tag_entry.tag == "":
                raise TagNotFoundException
            return tag_entry

        except Exception as e:
            print(f"Error removing tag: {e}")
            await session.rollback()
            raise InternalServerErrorException