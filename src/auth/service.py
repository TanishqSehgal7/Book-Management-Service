from starlette import status

from src.errors_exceptions import UserAlreadyExistsException, UserNotFoundException, InvalidCredentialsException
from .sqlmodels import User
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from .models import UserSignUpModel
from fastapi.responses import JSONResponse
from .utils import generate_password_hash

class AuthService:

    async def get_existing_user_by_email(self, email: str, session: AsyncSession):
        statement = select(User).where(User.email == email)
        results = await session.execute(statement)
        user = results.scalar_one_or_none()
        if user is None:
            raise UserNotFoundException
        return user

    async def create_user(self, user_data: UserSignUpModel, session: AsyncSession) -> User:
        if await self.get_existing_user_by_email(user_data.email, session):
            raise UserAlreadyExistsException
        else:
            new_user = User(**user_data.model_dump())
            new_user.password = generate_password_hash(user_data.password)
            session.add(new_user)
            await session.commit()
            await session.refresh(new_user)
            return new_user
