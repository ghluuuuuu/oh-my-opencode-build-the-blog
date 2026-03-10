from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.database import get_db
from app.schemas import (
    ColumnCreate, ColumnUpdate, ColumnResponse,
    ArticleCreate, ArticleUpdate, ArticleResponse,
    CommentCreate, CommentResponse,
    SiteConfigUpdate, SiteConfigResponse
)
from app.services.column_service import ColumnService
from app.services.article_service import ArticleService
from app.services.comment_service import CommentService
from app.services.site_config_service import SiteConfigService

router = APIRouter(prefix="/api", tags=["api"])
security = HTTPBearer()


# ============= Columns API =============
@router.get("/columns", response_model=List[ColumnResponse])
async def api_list_columns(db: AsyncSession = Depends(get_db)):
    """Get all columns."""
    column_service = ColumnService(db)
    columns = await column_service.get_all()
    return columns


@router.post("/columns", response_model=ColumnResponse, status_code=status.HTTP_201_CREATED)
async def api_create_column(
    column_data: ColumnCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new column."""
    column_service = ColumnService(db)
    
    existing = await column_service.get_by_slug(column_data.slug)
    if existing:
        raise HTTPException(status_code=400, detail="Slug already exists")
    
    return await column_service.create(column_data)


@router.put("/columns/{column_id}", response_model=ColumnResponse)
async def api_update_column(
    column_id: int,
    column_data: ColumnUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a column."""
    column_service = ColumnService(db)
    column = await column_service.update(column_id, column_data)
    if not column:
        raise HTTPException(status_code=404, detail="Column not found")
    return column


@router.delete("/columns/{column_id}", status_code=status.HTTP_204_NO_CONTENT)
async def api_delete_column(
    column_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete a column."""
    column_service = ColumnService(db)
    success = await column_service.delete(column_id)
    if not success:
        raise HTTPException(status_code=404, detail="Column not found")


# ============= Articles API =============
@router.get("/articles")
async def api_list_articles(
    page: int = 1,
    per_page: int = 10,
    status: Optional[str] = None,
    column_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get paginated articles."""
    article_service = ArticleService(db)
    articles, total = await article_service.get_all(
        page=page,
        per_page=per_page,
        status=status,
        column_id=column_id
    )
    return {
        "articles": articles,
        "total": total,
        "page": page,
        "per_page": per_page
    }


@router.get("/articles/{article_id}")
async def api_get_article(
    article_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get article by ID."""
    article_service = ArticleService(db)
    article = await article_service.get_by_id(article_id)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article


@router.post("/articles", status_code=status.HTTP_201_CREATED)
async def api_create_article(
    article_data: ArticleCreate,
    author_id: int = 1,
    db: AsyncSession = Depends(get_db)
):
    """Create a new article."""
    article_service = ArticleService(db)
    
    existing = await article_service.get_by_slug(article_data.slug)
    if existing:
        raise HTTPException(status_code=400, detail="Slug already exists")
    
    return await article_service.create(article_data, author_id)


@router.put("/articles/{article_id}")
async def api_update_article(
    article_id: int,
    article_data: ArticleUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update an article."""
    article_service = ArticleService(db)
    article = await article_service.update(article_id, article_data)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article


@router.delete("/articles/{article_id}", status_code=status.HTTP_204_NO_CONTENT)
async def api_delete_article(
    article_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete an article."""
    article_service = ArticleService(db)
    success = await article_service.delete(article_id)
    if not success:
        raise HTTPException(status_code=404, detail="Article not found")


# ============= Comments API =============
@router.get("/comments")
async def api_list_comments(
    page: int = 1,
    per_page: int = 20,
    article_id: Optional[int] = None,
    is_approved: Optional[bool] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get paginated comments."""
    comment_service = CommentService(db)
    comments, total = await comment_service.get_all(
        page=page,
        per_page=per_page,
        article_id=article_id,
        is_approved=is_approved
    )
    return {
        "comments": comments,
        "total": total,
        "page": page,
        "per_page": per_page
    }


@router.post("/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
async def api_create_comment(
    comment_data: CommentCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new comment."""
    comment_service = CommentService(db)
    return await comment_service.create(comment_data)


@router.post("/comments/{comment_id}/approve", response_model=CommentResponse)
async def api_approve_comment(
    comment_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Approve a comment."""
    comment_service = CommentService(db)
    comment = await comment_service.approve(comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    return comment


@router.delete("/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def api_delete_comment(
    comment_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete a comment."""
    comment_service = CommentService(db)
    success = await comment_service.delete(comment_id)
    if not success:
        raise HTTPException(status_code=404, detail="Comment not found")


# ============= Site Config API =============
@router.get("/config")
async def api_get_config(db: AsyncSession = Depends(get_db)):
    """Get all site configuration."""
    site_config_service = SiteConfigService(db)
    return await site_config_service.get_all()


@router.put("/config/{key}")
async def api_update_config(
    key: str,
    config_data: SiteConfigUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a configuration value."""
    site_config_service = SiteConfigService(db)
    config = await site_config_service.set(key, config_data.value)
    return config