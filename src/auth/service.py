from starlette import status
from .sqlmodels import User
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from .models import UserSignUpModel
from fastapi.responses import JSONResponse
from .utils import generate_password_hash

class AuthService:

    async def does_user_exist(self, email: str, session: AsyncSession) -> bool:
        statement = select(User).where(User.email == email)
        results = await session.execute(statement)
        user = results.first()
        return user is not None
    
    async def get_user_by_email(self, email: str, session: AsyncSession) -> User:
        statement = select(User).where(User.email == email)
        results = await session.execute(statement)
        user = results.first()
        print(f"User fetched by email {email}: {user}")  # Debugging statement
        return user[0] if user else None

    async def create_user(self, user_data: UserSignUpModel, session: AsyncSession) -> User:
        if await self.does_user_exist(user_data.email, session):
            return JSONResponse(content={"message": "User already exists with this email"}, status_code=status.HTTP_400_BAD_REQUEST)
        else:
            new_user = User(**user_data.model_dump())
            new_user.password = generate_password_hash(user_data.password)
            session.add(new_user)
            await session.commit()
            await session.refresh(new_user)
            return new_user

    async def user_signup(self, user_data: User, session: AsyncSession) -> User:
        if await self.does_user_exist(user_data.email, session):
            return JSONResponse(content={"message": "User already exists with this email"}, status_code=status.HTTP_400_BAD_REQUEST)
        else:
            new_user = User(**user_data.model_dump())
            session.add(new_user)
            await session.commit()
            await session.refresh(new_user)
            return new_user
