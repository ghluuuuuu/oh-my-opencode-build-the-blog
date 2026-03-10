from fastapi import APIRouter, Request, Depends, Form, Query, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
import markdown

from app.database import get_db
from app.services.column_service import ColumnService
from app.services.article_service import ArticleService
from app.services.comment_service import CommentService
from app.services.site_config_service import SiteConfigService
from app.services.visit_service import VisitService

router = APIRouter(tags=["blog"])
templates = Jinja2Templates(directory="templates")


async def get_site_context(db: AsyncSession) -> dict:
    """Get common site context for all pages."""
    site_config_service = SiteConfigService(db)
    column_service = ColumnService(db)
    
    config = await site_config_service.get_all()
    columns = await column_service.get_all()
    
    # Pre-calculate article counts for each column
    column_data = []
    for col in columns:
        count = await column_service.count_articles(col.id)
        column_data.append({
            "id": col.id,
            "name": col.name,
            "slug": col.slug,
            "article_count": count
        })
    
    return {
        "site_title": config.get("site_title", "My Blog"),
        "site_description": config.get("site_description", ""),
        "site_keywords": config.get("site_keywords", ""),
        "footer_text": config.get("footer_text", ""),
        "columns": column_data
    }


@router.get("/", response_class=HTMLResponse)
async def index(
    request: Request,
    page: int = Query(default=1, ge=1),
    column_id: Optional[int] = Query(default=None),
    db: AsyncSession = Depends(get_db)
):
    """Homepage - list published articles."""
    site_config_service = SiteConfigService(db)
    article_service = ArticleService(db)
    visit_service = VisitService(db)
    
    # Log visit
    await visit_service.log_visit(path="/", ip_address=request.client.host if request.client else None)
    
    # Get config
    config = await site_config_service.get_all()
    per_page = int(config.get("posts_per_page", 10))
    
    # Get articles
    articles, total = await article_service.get_published(
        page=page,
        per_page=per_page,
        column_id=column_id
    )
    
    total_pages = (total + per_page - 1) // per_page
    
    # Get context
    context = await get_site_context(db)
    
    return templates.TemplateResponse("blog/index.html", {
        "request": request,
        "articles": articles,
        "current_page": page,
        "total_pages": total_pages,
        "total": total,
        "filter_column": column_id,
        **context
    })


@router.get("/article/{slug}", response_class=HTMLResponse)
async def article_detail(
    request: Request,
    slug: str,
    db: AsyncSession = Depends(get_db)
):
    """Article detail page."""
    article_service = ArticleService(db)
    comment_service = CommentService(db)
    visit_service = VisitService(db)
    
    article = await article_service.get_by_slug_with_relationships(slug)
    if not article or article.status != "published":
        raise HTTPException(status_code=404, detail="Article not found")
    
    # Increment view count and log visit
    await article_service.increment_view_count(article.id)
    await visit_service.log_visit(
        path=f"/article/{slug}",
        article_id=article.id,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent")
    )
    
    # Get comments
    comments = await comment_service.get_approved_by_article(article.id)
    
    # Convert markdown to HTML
    article.content_html = markdown.markdown(
        article.content,
        extensions=["fenced_code", "tables", "toc"]
    )
    
    # Get context
    context = await get_site_context(db)
    
    return templates.TemplateResponse("blog/article.html", {
        "request": request,
        "article": article,
        "comments": comments,
        **context
    })


@router.post("/article/{slug}/comment", response_class=HTMLResponse)
async def submit_comment(
    request: Request,
    slug: str,
    author_name: str = Form(...),
    author_email: str = Form(default=""),
    content: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    """Submit a comment for an article."""
    article_service = ArticleService(db)
    comment_service = CommentService(db)
    site_config_service = SiteConfigService(db)
    
    article = await article_service.get_by_slug(slug)
    if not article or article.status != "published":
        raise HTTPException(status_code=404, detail="Article not found")
    
    from app.schemas.comment import CommentCreate
    comment_data = CommentCreate(
        article_id=article.id,
        author_name=author_name,
        author_email=author_email or None,
        content=content
    )
    
    await comment_service.create(
        comment_data,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent")
    )
    
    # Check if comments require approval
    config = await site_config_service.get_all()
    require_approval = config.get("comments_require_approval", "true").lower() == "true"
    
    # Redirect back to article
    return templates.TemplateResponse("blog/comment_submitted.html", {
        "request": request,
        "article": article,
        "require_approval": require_approval,
        **await get_site_context(db)
    })


@router.get("/column/{slug}", response_class=HTMLResponse)
async def column_articles(
    request: Request,
    slug: str,
    page: int = Query(default=1, ge=1),
    db: AsyncSession = Depends(get_db)
):
    """List articles in a column."""
    column_service = ColumnService(db)
    article_service = ArticleService(db)
    site_config_service = SiteConfigService(db)
    
    column = await column_service.get_by_slug(slug)
    if not column or not column.is_active:
        raise HTTPException(status_code=404, detail="Column not found")
    
    config = await site_config_service.get_all()
    per_page = int(config.get("posts_per_page", 10))
    
    articles, total = await article_service.get_published(
        page=page,
        per_page=per_page,
        column_id=column.id
    )
    
    total_pages = (total + per_page - 1) // per_page
    context = await get_site_context(db)
    
    return templates.TemplateResponse("blog/column.html", {
        "request": request,
        "column": column,
        "articles": articles,
        "current_page": page,
        "total_pages": total_pages,
        "total": total,
        **context
    })


@router.get("/search", response_class=HTMLResponse)
async def search(
    request: Request,
    q: str = Query(default=""),
    page: int = Query(default=1, ge=1),
    db: AsyncSession = Depends(get_db)
):
    """Search articles."""
    article_service = ArticleService(db)
    site_config_service = SiteConfigService(db)
    
    config = await site_config_service.get_all()
    per_page = int(config.get("posts_per_page", 10))
    
    if q:
        articles, total = await article_service.search(q, page, per_page)
    else:
        articles, total = [], 0
    
    total_pages = (total + per_page - 1) // per_page
    context = await get_site_context(db)
    
    return templates.TemplateResponse("blog/search.html", {
        "request": request,
        "query": q,
        "articles": articles,
        "current_page": page,
        "total_pages": total_pages,
        "total": total,
        **context
    })