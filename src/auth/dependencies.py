from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.exceptions import HTTPException
from starlette import status
from sqlalchemy.ext.asyncio import AsyncSession
from src.auth.utils import decode_access_token
from src.db.redis import token_in_blocklist
from src.db.main import get_session
from src.auth.service import AuthService
from typing import List

auth_service = AuthService()

class TokenBearer(HTTPBearer):

    def __init__(self, auto_error: bool = True):
        super().__init__(auto_error=auto_error)

    async def __call__(self, request: Request) -> HTTPAuthorizationCredentials:
        creds = await super().__call__(request)
        token = creds.credentials
        token_data = decode_access_token(token)
         
        if not self.token_validate(token):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                                 detail="Invalid or expired token")

        if await token_in_blocklist(token_data.get("jti")):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                                 detail={"message": "Token has been blocklisted. Please log in again."})
         
        print(f"Creds Scheme: {creds.scheme}, Token: {creds.credentials}")  # Debugging statemen
        print(f"AccessTokenBearer called with credentials: {creds}")  # Debugging statement

        self.verify_token_data(token_data)
        return token_data
    
    def verify_token_data(self, token_data: dict) -> None:
        raise NotImplementedError("Subclasses must implement this method")
    

    def token_validate(self, token: str) -> bool:
        token_data = decode_access_token(token)
        if token_data:
            return True
        else:
            return False


class AccessTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and token_data['refresh']:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                 detail="Please provide an access token, not a refresh token.")

class RefreshTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and not token_data['refresh']:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                 detail="Please provide a refresh token, not an access token.")


async def get_current_user(token_data: dict = Depends(AccessTokenBearer())
                     , session: AsyncSession = Depends(get_session)):
    user_email = token_data['user']['email']
    user = await auth_service.get_user_by_email(user_email, session)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


class RoleChecker:
    def __init__(self, allowed_role: List[str]) -> None:
        self.allowed_role = allowed_role

    def __call__(self, current_user: dict = Depends(get_current_user)):
        if current_user.role not in self.allowed_role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Operation not permitted")
        return True
