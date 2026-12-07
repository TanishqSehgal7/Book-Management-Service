from typing import Any, Callable
from fastapi.requests import Request
from fastapi.responses import JSONResponse

class BaseException(Exception):
    """Base class for all custom exceptions."""
    pass


class InvalidTokenException(BaseException):
    """Exception raised for invalid tokens."""
    pass


class RevokedTokenException(BaseException):
    """Exception raised for revoked tokens."""
    pass

class AccessTokeRequriedException(BaseException):
    """Exception raised when access token is required but not provided."""
    pass

class RefreshTokenRequiredException(BaseException):
    """Exception raised when refresh token is required but not provided."""
    pass

class UserNotFoundException(BaseException):
    """Exception raised when a user is not found."""
    pass

class BookNotFoundException(BaseException):
    """Exception raised when a book is not found."""
    pass

class UserAlreadyExistsException(BaseException):
    """Exception raised when a user already exists."""
    pass

class InvalidCredentialsException(BaseException):
    """Exception raised for invalid credentials."""
    pass

class InsufficientPermissionsException(BaseException):
    """Exception raised when a user does not have sufficient permissions."""
    pass

class BookNotFoundException(BaseException):
    """Exception raised when a book is not found."""
    pass

class TagNotFoundException(BaseException):
    """Exception raised when a tag is not found."""
    pass

class TagAlreadyExistsException(BaseException):
    """Exception raised when a tag already exists."""
    pass

class InvalidTagsException(BaseException):
    """Exception raised when a tag outside the allowed list is given."""
    pass

class InternalServerErrorException(BaseException):
    """Exception raised for internal server errors."""
    pass

class CannotAddReviewException(BaseException):
    """Exception raised when a review cannot be added."""
    pass


def create_exception_handler(status_code: int, detail: Any) -> Callable[[Request, Exception], JSONResponse]:
    async def exception_handler(request: Request, exception: BaseException):
        return JSONResponse(
            status_code=status_code,
            content={"message": detail},
        )
    return exception_handler