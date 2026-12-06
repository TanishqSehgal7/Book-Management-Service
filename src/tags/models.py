from enum import StrEnum
from datetime import datetime
import uuid

from pydantic import BaseModel


class ProgressTags(StrEnum):
    TO_READ = "To Read"
    UP_NEXT = "Up Next"
    CURRENTLY_READING = "Currently Reading"
    ON_HOLD = "On Hold"
    FINISHED = "Finished"
    DID_NOT_FINISH = "Did Not Finish"
    RE_READING = "Re-Reading"


class TagEntryModel(BaseModel):
    user_id: uuid.UUID
    book_id: uuid.UUID
    tag: str
    tag_added_at: datetime
    tag_updated_at: datetime


class TagCreateResponseModel(BaseModel):
    message: str
    data: TagEntryModel


class TagUpdateResponseModel(BaseModel):
    message: str
    data: TagEntryModel