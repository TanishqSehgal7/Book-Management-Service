from fastapi import APIRouter, Depends, HTTPException, status
from src.auth.models import UserLoginModel, UserLoginResponseModel, UserSignUpModel, UserSignUpResponseModel, UserBooksModel
from src.auth.utils import REFRESH_TOKEN_EXPIRE_MINUTES, verify_password
from .service import AuthService
from src.db.main import get_session
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.responses import JSONResponse
from datetime import datetime, timedelta
from src.auth.utils import create_access_token
import logging
from src.auth.dependencies import AccessTokenBearer, RefreshTokenBearer, get_current_user, RoleChecker
from src.db.redis import add_jti_to_blocklist, JTI_EXPIRY


auth_router = APIRouter()
auth_service = AuthService()
access_token_bearer = AccessTokenBearer()
roleChecker = RoleChecker(allowed_role=["admin", "user"])

@auth_router.post("/signup", status_code=status.HTTP_201_CREATED, response_model=UserSignUpResponseModel)
async def user_signup(user_signup_data: UserSignUpModel, session: AsyncSession = Depends(get_session)):
    email = user_signup_data.email
    user_exists = await auth_service.does_user_exist(email,session)
    if user_exists:
        return JSONResponse(content={"message": "User already exists with this email"}, status_code=status.HTTP_400_BAD_REQUEST)
    else:
        new_user = await auth_service.create_user(user_signup_data, session)
        return JSONResponse(content={"message": "User created successfully", "user": {"id": str(new_user.uid), "email": new_user.email}})


# JWT - JSON Web Token (a client side authentication mechanism that allows the 
# server to verify the authenticity of the client without storing any session 
# information on the server side)
# JWT contains information about a user and is signed by the server using a 
# secret key. The client can then use this token to authenticate itself in 
# subsequent requests to the server. JWT is encoded in JSON format and 
# consists of three parts: header, payload, and signature. The header contains
# information about the algorithm used to sign the token, the payload contains
# the user information, and the signature is used to verify the authenticity of
# the token. 

# Client sends JWT in the Authorization header of the request to the server. 
# The server then verifies the signature of the token using the secret key 
# and extracts the user information from the payload. 
# If the signature is valid, the server grants access to the requested resource.

@auth_router.post("/login", status_code=status.HTTP_200_OK)
async def user_login(user_login_data: UserLoginModel, session: AsyncSession = Depends(get_session)):
    email = user_login_data.email
    password = user_login_data.password
    user = await auth_service.get_user_by_email(email, session)
    if not user:
        logging.error(f"User with email {email} not found")
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"message": "User not found with this email"})
    
    if user is not None:
        is_password_valid = verify_password(password, user.password)
        logging.info(f"Password verification done for user {email}: {is_password_valid}")
        if is_password_valid:
            user_uid = str(user.uid)
            access_token = create_access_token(
                data={
                      "uid": user_uid, 
                      "email": user.email
                    }
                )
            logging.info(f"Access token created for user {email}: {access_token}")
            refresh_token = create_access_token(
                data={
                        "uid": user_uid,
                        "email": user.email
                    },
                expiry=timedelta(minutes=REFRESH_TOKEN_EXPIRE_MINUTES),
                refresh=True
            )
            logging.info(f"Refresh token created for user {email}: {refresh_token}")
            login_response = UserLoginResponseModel(
                access_token=access_token,
                refresh_token=refresh_token
            ).model_dump()
            return JSONResponse(
                content={"message": "Logged in Successfully!", "data": login_response},
                status_code=status.HTTP_200_OK
            )
    else:
        return JSONResponse(
            content={"message": "Invalid email or password"},
            status_code=status.HTTP_401_UNAUTHORIZED
        )

@auth_router.get("/refresh_token", status_code=status.HTTP_200_OK)
async def refresh_token(token_details: dict = Depends(RefreshTokenBearer())):
    expiry_date = token_details["exp"]
    print(f"Token expiry date: {expiry_date}")
    if datetime.fromtimestamp(expiry_date) > datetime.now():
        new_access_token = create_access_token(
            data=token_details["user"]
        )
        return JSONResponse(content={"New Access Token": new_access_token}, 
                            status_code=status.HTTP_200_OK
        )
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                        detail="Refresh token has expired. Please log in again.")


@auth_router.get("/logout", status_code=status.HTTP_200_OK)
async def revoke_token(token_details: dict = Depends(AccessTokenBearer())):
    jti = token_details.get("jti")
    if jti:
        await add_jti_to_blocklist(jti, JTI_EXPIRY)
    return JSONResponse(content={"message": "Token revoked successfully"}, 
                        status_code=status.HTTP_200_OK
        )

@auth_router.get("/me", status_code=status.HTTP_200_OK, dependencies=[Depends(roleChecker)], response_model=UserSignUpResponseModel)
async def get_me(user_details: dict = Depends(get_current_user)):
    user_payload = user_details.model_dump(mode='json') if hasattr(user_details, 'model_dump') else user_details
    print(f"User details fetched successfully: {user_details}\n")  # Log the user details
    print(f"User books fetched successfully: {getattr(user_details, 'books', [])}\n")
    # Ensure books are serialized (they should be loaded via lazy="selectin" on User.books)
    if 'books' not in user_payload or user_payload['books'] is None:
        user_payload['books'] = [book.model_dump(mode='json') if hasattr(book, 'model_dump') else book for book in getattr(user_details, 'books', [])]
    return JSONResponse(content={"message": "User fetched successfully", "data": user_payload}, 
                        status_code=status.HTTP_200_OK)




