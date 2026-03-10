from fastapi import APIRouter, Request, Depends, Form, Query, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.routes.auth import require_admin
from app.services.column_service import ColumnService
from app.services.article_service import ArticleService
from app.services.comment_service import CommentService
from app.services.site_config_service import SiteConfigService
from app.services.visit_service import VisitService

router = APIRouter(prefix="/admin", tags=["admin"])
templates = Jinja2Templates(directory="templates")


async def get_site_config(db: AsyncSession) -> dict:
    """Get site config for templates."""
    site_config_service = SiteConfigService(db)
    return await site_config_service.get_all()


# ============= Dashboard =============
@router.get("", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Admin dashboard."""
    article_service = ArticleService(db)
    comment_service = CommentService(db)
    visit_service = VisitService(db)
    site_config = await get_site_config(db)
    
    # Get stats
    _, total_articles = await article_service.get_all()
    _, published_articles = await article_service.get_all(status="published")
    total_comments = await comment_service.count_all()
    pending_comments = await comment_service.count_pending()
    visit_stats = await visit_service.get_stats_summary()
    
    # Recent articles
    recent_articles = await article_service.get_recent(5)
    
    # Popular articles
    popular = await visit_service.get_popular_articles(5)
    
    return templates.TemplateResponse("admin/dashboard.html", {
        "request": request,
        "admin": admin,
        "stats": {
            "total_articles": total_articles,
            "published_articles": published_articles,
            "total_comments": total_comments,
            "pending_comments": pending_comments,
            **visit_stats
        },
        "recent_articles": recent_articles,
        "popular_articles": popular,
        "site_config": site_config
    })


# ============= Columns =============
@router.get("/columns", response_class=HTMLResponse)
async def list_columns(
    request: Request,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """List all columns."""
    column_service = ColumnService(db)
    site_config = await get_site_config(db)
    columns = await column_service.get_all(include_inactive=True)
    
    # Build column data with article counts
    column_data = []
    for column in columns:
        parent_name = column.parent.name if column.parent else None
        column_data.append({
            "id": column.id,
            "name": column.name,
            "slug": column.slug,
            "description": column.description,
            "parent_id": column.parent_id,
            "parent_name": parent_name,
            "sort_order": column.sort_order,
            "is_active": column.is_active,
            "article_count": await column_service.count_articles(column.id)
        })
    
    return templates.TemplateResponse("admin/columns.html", {
        "request": request,
        "admin": admin,
        "columns": column_data,
        "site_config": site_config
    })


@router.get("/columns/create", response_class=HTMLResponse)
async def create_column_page(
    request: Request,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Render create column form."""
    column_service = ColumnService(db)
    site_config = await get_site_config(db)
    columns = await column_service.get_all(include_inactive=True)
    
    return templates.TemplateResponse("admin/column_form.html", {
        "request": request,
        "admin": admin,
        "column": None,
        "parent_columns": columns,
        "mode": "create",
        "site_config": site_config
    })


@router.post("/columns/create")
async def create_column(
    request: Request,
    admin: dict = Depends(require_admin),
    name: str = Form(...),
    slug: str = Form(...),
    description: str = Form(default=""),
    parent_id: Optional[int] = Form(default=None),
    sort_order: int = Form(default=0),
    is_active: bool = Form(default=True),
    db: AsyncSession = Depends(get_db)
):
    """Create a new column."""
    column_service = ColumnService(db)
    site_config = await get_site_config(db)
    
    # Check if slug exists
    existing = await column_service.get_by_slug(slug)
    if existing:
        columns = await column_service.get_all(include_inactive=True)
        return templates.TemplateResponse("admin/column_form.html", {
            "request": request,
            "admin": admin,
            "column": None,
            "parent_columns": columns,
            "mode": "create",
            "error": "Slug 已存在",
            "site_config": site_config
        })
    
    from app.schemas.column import ColumnCreate
    column_data = ColumnCreate(
        name=name,
        slug=slug,
        description=description or None,
        parent_id=parent_id,
        sort_order=sort_order,
        is_active=is_active
    )
    
    await column_service.create(column_data)
    return RedirectResponse(url="/admin/columns", status_code=302)


@router.get("/columns/{column_id}/edit", response_class=HTMLResponse)
async def edit_column_page(
    request: Request,
    column_id: int,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Render edit column form."""
    column_service = ColumnService(db)
    site_config = await get_site_config(db)
    column = await column_service.get_by_id(column_id)
    
    if not column:
        raise HTTPException(status_code=404, detail="Column not found")
    
    columns = await column_service.get_all(include_inactive=True)
    parent_columns = [c for c in columns if c.id != column_id]
    
    return templates.TemplateResponse("admin/column_form.html", {
        "request": request,
        "admin": admin,
        "column": column,
        "parent_columns": parent_columns,
        "mode": "edit",
        "site_config": site_config
    })


@router.post("/columns/{column_id}/edit")
async def update_column(
    request: Request,
    column_id: int,
    admin: dict = Depends(require_admin),
    name: str = Form(...),
    slug: str = Form(...),
    description: str = Form(default=""),
    parent_id: Optional[int] = Form(default=None),
    sort_order: int = Form(default=0),
    is_active: bool = Form(default=False),
    db: AsyncSession = Depends(get_db)
):
    """Update a column."""
    column_service = ColumnService(db)
    site_config = await get_site_config(db)
    
    existing = await column_service.get_by_slug(slug)
    if existing and existing.id != column_id:
        column = await column_service.get_by_id(column_id)
        columns = await column_service.get_all(include_inactive=True)
        return templates.TemplateResponse("admin/column_form.html", {
            "request": request,
            "admin": admin,
            "column": column,
            "parent_columns": columns,
            "mode": "edit",
            "error": "Slug 已存在",
            "site_config": site_config
        })
    
    from app.schemas.column import ColumnUpdate
    column_data = ColumnUpdate(
        name=name,
        slug=slug,
        description=description or None,
        parent_id=parent_id,
        sort_order=sort_order,
        is_active=is_active
    )
    
    await column_service.update(column_id, column_data)
    return RedirectResponse(url="/admin/columns", status_code=302)


@router.post("/columns/{column_id}/delete")
async def delete_column(
    column_id: int,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Delete a column."""
    column_service = ColumnService(db)
    await column_service.delete(column_id)
    return RedirectResponse(url="/admin/columns", status_code=302)


# ============= Articles =============
@router.get("/articles", response_class=HTMLResponse)
async def list_articles(
    request: Request,
    page: int = Query(default=1, ge=1),
    status: Optional[str] = Query(default=None),
    column_id: Optional[int] = Query(default=None),
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """List all articles with pagination."""
    article_service = ArticleService(db)
    column_service = ColumnService(db)
    site_config = await get_site_config(db)
    
    articles, total = await article_service.get_all(
        page=page,
        per_page=15,
        status=status,
        column_id=column_id
    )
    
    columns = await column_service.get_all(include_inactive=True)
    total_pages = (total + 14) // 15
    
    return templates.TemplateResponse("admin/articles.html", {
        "request": request,
        "admin": admin,
        "articles": articles,
        "columns": columns,
        "current_page": page,
        "total_pages": total_pages,
        "total": total,
        "filter_status": status,
        "filter_column": column_id,
        "site_config": site_config
    })


@router.get("/articles/create", response_class=HTMLResponse)
async def create_article_page(
    request: Request,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Render create article form."""
    column_service = ColumnService(db)
    site_config = await get_site_config(db)
    columns = await column_service.get_all()
    
    return templates.TemplateResponse("admin/article_form.html", {
        "request": request,
        "admin": admin,
        "article": None,
        "columns": columns,
        "mode": "create",
        "site_config": site_config
    })


@router.post("/articles/create")
async def create_article(
    request: Request,
    admin: dict = Depends(require_admin),
    title: str = Form(...),
    slug: str = Form(...),
    summary: str = Form(default=""),
    content: str = Form(...),
    cover_image: str = Form(default=""),
    status: str = Form(default="draft"),
    column_id: Optional[int] = Form(default=None),
    is_top: bool = Form(default=False),
    db: AsyncSession = Depends(get_db)
):
    """Create a new article."""
    article_service = ArticleService(db)
    column_service = ColumnService(db)
    site_config = await get_site_config(db)
    
    existing = await article_service.get_by_slug(slug)
    if existing:
        columns = await column_service.get_all()
        return templates.TemplateResponse("admin/article_form.html", {
            "request": request,
            "admin": admin,
            "article": None,
            "columns": columns,
            "mode": "create",
            "error": "Slug 已存在",
            "site_config": site_config
        })
    
    from app.schemas.article import ArticleCreate
    article_data = ArticleCreate(
        title=title,
        slug=slug,
        summary=summary or None,
        content=content,
        cover_image=cover_image or None,
        status=status,
        column_id=column_id,
        is_top=is_top
    )
    
    await article_service.create(article_data, admin["id"])
    return RedirectResponse(url="/admin/articles", status_code=302)


@router.get("/articles/{article_id}/edit", response_class=HTMLResponse)
async def edit_article_page(
    request: Request,
    article_id: int,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Render edit article form."""
    article_service = ArticleService(db)
    column_service = ColumnService(db)
    site_config = await get_site_config(db)
    
    article = await article_service.get_by_id(article_id)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    columns = await column_service.get_all()
    
    return templates.TemplateResponse("admin/article_form.html", {
        "request": request,
        "admin": admin,
        "article": article,
        "columns": columns,
        "mode": "edit",
        "site_config": site_config
    })


@router.post("/articles/{article_id}/edit")
async def update_article(
    request: Request,
    article_id: int,
    admin: dict = Depends(require_admin),
    title: str = Form(...),
    slug: str = Form(...),
    summary: str = Form(default=""),
    content: str = Form(...),
    cover_image: str = Form(default=""),
    status: str = Form(default="draft"),
    column_id: Optional[int] = Form(default=None),
    is_top: bool = Form(default=False),
    db: AsyncSession = Depends(get_db)
):
    """Update an article."""
    article_service = ArticleService(db)
    column_service = ColumnService(db)
    site_config = await get_site_config(db)
    
    existing = await article_service.get_by_slug(slug)
    if existing and existing.id != article_id:
        article = await article_service.get_by_id(article_id)
        columns = await column_service.get_all()
        return templates.TemplateResponse("admin/article_form.html", {
            "request": request,
            "admin": admin,
            "article": article,
            "columns": columns,
            "mode": "edit",
            "error": "Slug 已存在",
            "site_config": site_config
        })
    
    from app.schemas.article import ArticleUpdate
    article_data = ArticleUpdate(
        title=title,
        slug=slug,
        summary=summary or None,
        content=content,
        cover_image=cover_image or None,
        status=status,
        column_id=column_id,
        is_top=is_top
    )
    
    await article_service.update(article_id, article_data)
    return RedirectResponse(url="/admin/articles", status_code=302)


@router.post("/articles/{article_id}/delete")
async def delete_article(
    article_id: int,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Delete an article."""
    article_service = ArticleService(db)
    await article_service.delete(article_id)
    return RedirectResponse(url="/admin/articles", status_code=302)


# ============= Comments =============
@router.get("/comments", response_class=HTMLResponse)
async def list_comments(
    request: Request,
    page: int = Query(default=1, ge=1),
    is_approved: Optional[bool] = Query(default=None),
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """List all comments with pagination."""
    comment_service = CommentService(db)
    article_service = ArticleService(db)
    site_config = await get_site_config(db)
    
    comments, total = await comment_service.get_all(
        page=page,
        per_page=20,
        is_approved=is_approved
    )
    
    # Get article info for each comment
    comment_data = []
    for comment in comments:
        article = await article_service.get_by_id(comment.article_id) if comment.article_id else None
        comment_data.append({
            "id": comment.id,
            "article_id": comment.article_id,
            "article_title": article.title if article else "Unknown",
            "article_slug": article.slug if article else "",
            "author_name": comment.author_name,
            "author_email": comment.author_email,
            "content": comment.content,
            "is_approved": comment.is_approved,
            "created_at": comment.created_at
        })
    
    total_pages = (total + 19) // 20
    
    return templates.TemplateResponse("admin/comments.html", {
        "request": request,
        "admin": admin,
        "comments": comment_data,
        "current_page": page,
        "total_pages": total_pages,
        "total": total,
        "filter_approved": is_approved,
        "site_config": site_config
    })


@router.post("/comments/{comment_id}/approve")
async def approve_comment(
    comment_id: int,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Approve a comment."""
    comment_service = CommentService(db)
    await comment_service.approve(comment_id)
    return RedirectResponse(url="/admin/comments", status_code=302)


@router.post("/comments/{comment_id}/reject")
async def reject_comment(
    comment_id: int,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Reject a comment."""
    comment_service = CommentService(db)
    await comment_service.reject(comment_id)
    return RedirectResponse(url="/admin/comments", status_code=302)


@router.post("/comments/{comment_id}/delete")
async def delete_comment(
    comment_id: int,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Delete a comment."""
    comment_service = CommentService(db)
    await comment_service.delete(comment_id)
    return RedirectResponse(url="/admin/comments", status_code=302)


# ============= Site Settings =============
@router.get("/settings", response_class=HTMLResponse)
async def settings_page(
    request: Request,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Render settings page."""
    site_config = await get_site_config(db)
    
    return templates.TemplateResponse("admin/settings.html", {
        "request": request,
        "admin": admin,
        "config": site_config,
        "site_config": site_config
    })


@router.post("/settings")
async def update_settings(
    request: Request,
    admin: dict = Depends(require_admin),
    site_title: str = Form(default="My Blog"),
    site_description: str = Form(default=""),
    site_keywords: str = Form(default=""),
    footer_text: str = Form(default=""),
    posts_per_page: int = Form(default=10),
    db: AsyncSession = Depends(get_db)
):
    """Update site settings."""
    site_config_service = SiteConfigService(db)
    
    await site_config_service.update_multiple({
        "site_title": site_title,
        "site_description": site_description,
        "site_keywords": site_keywords,
        "footer_text": footer_text,
        "posts_per_page": str(posts_per_page)
    })
    
    return RedirectResponse(url="/admin/settings", status_code=302)


# ============= Statistics =============
@router.get("/statistics", response_class=HTMLResponse)
async def statistics_page(
    request: Request,
    admin: dict = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Render statistics page."""
    visit_service = VisitService(db)
    site_config = await get_site_config(db)
    
    stats = await visit_service.get_stats_summary()
    visits_by_date = await visit_service.get_visits_by_date(30)
    popular_articles = await visit_service.get_popular_articles(10)
    popular_paths = await visit_service.get_popular_paths(20)
    
    return templates.TemplateResponse("admin/statistics.html", {
        "request": request,
        "admin": admin,
        "stats": stats,
        "visits_by_date": visits_by_date,
        "popular_articles": popular_articles,
        "popular_paths": popular_paths,
        "site_config": site_config
    })