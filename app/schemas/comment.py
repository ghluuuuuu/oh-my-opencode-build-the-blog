from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class CommentBase(BaseModel):
    author_name: str = Field(..., min_length=1, max_length=100)
    author_email: Optional[EmailStr] = None
    content: str = Field(..., min_length=1, max_length=2000)


class CommentCreate(CommentBase):
    article_id: int


class CommentUpdate(BaseModel):
    is_approved: Optional[bool] = None


class CommentResponse(CommentBase):
    id: int
    article_id: int
    is_approved: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class CommentListResponse(BaseModel):
    id: int
    article_id: int
    author_name: str
    content: str
    is_approved: bool
    created_at: datetime
    
    class Config:
        from_attributes = True