from pydantic import BaseModel
import uuid
from datetime import datetime

class ReviewModel(BaseModel):
    uid: uuid.UUID
    rating: int
    review_text: str
    user_id: uuid.UUID
    book_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

class ReviewCreateModel(BaseModel):
    rating: int
    review_text: str