from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ArticleBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    slug: str = Field(..., min_length=1, max_length=200)
    summary: Optional[str] = None
    content: str = Field(..., min_length=1)
    cover_image: Optional[str] = None
    status: str = "draft"
    column_id: Optional[int] = None
    is_top: bool = False


class ArticleCreate(ArticleBase):
    pass


class ArticleUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    slug: Optional[str] = Field(None, min_length=1, max_length=200)
    summary: Optional[str] = None
    content: Optional[str] = Field(None, min_length=1)
    cover_image: Optional[str] = None
    status: Optional[str] = None
    column_id: Optional[int] = None
    is_top: Optional[bool] = None


class ArticleResponse(ArticleBase):
    id: int
    author_id: int
    view_count: int
    published_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ArticleListResponse(BaseModel):
    id: int
    title: str
    slug: str
    summary: Optional[str] = None
    cover_image: Optional[str] = None
    status: str
    column_id: Optional[int] = None
    view_count: int
    is_top: bool
    published_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ArticleDetailResponse(ArticleListResponse):
    content: str
    comments: List["CommentBriefResponse"] = []


class CommentBriefResponse(BaseModel):
    id: int
    author_name: str
    content: str
    created_at: datetime
    
    class Config:
        from_attributes = True