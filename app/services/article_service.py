from typing import List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, and_
from sqlalchemy.orm import selectinload
from datetime import datetime
from app.models.article import Article
from app.schemas.article import ArticleCreate, ArticleUpdate


class ArticleService:
    """Service for article management."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_all(
        self,
        page: int = 1,
        per_page: int = 10,
        status: Optional[str] = None,
        column_id: Optional[int] = None,
        include_inactive: bool = False,
        eager_load_relationships: bool = False
    ) -> Tuple[List[Article], int]:
        """Get paginated articles."""
        query = select(Article)
        
        if eager_load_relationships:
            query = query.options(selectinload(Article.column))
        
        if status:
            query = query.where(Article.status == status)
        if column_id:
            query = query.where(Article.column_id == column_id)
        
        # Count total
        count_query = select(func.count(Article.id))
        if status:
            count_query = count_query.where(Article.status == status)
        if column_id:
            count_query = count_query.where(Article.column_id == column_id)
        
        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Paginate
        query = query.order_by(desc(Article.is_top), desc(Article.created_at))
        query = query.offset((page - 1) * per_page).limit(per_page)
        
        result = await self.db.execute(query)
        articles = result.scalars().all()
        
        return articles, total
    
    async def get_published(
        self,
        page: int = 1,
        per_page: int = 10,
        column_id: Optional[int] = None
    ) -> Tuple[List[Article], int]:
        """Get published articles for public view."""
        query = select(Article).options(selectinload(Article.column))
        
        if column_id:
            query = query.where(Article.column_id == column_id)
        
        # Count total
        count_query = select(func.count(Article.id))
        if column_id:
            count_query = count_query.where(Article.column_id == column_id)
        
        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Add the published status filter
        query = query.where(Article.status == "published")
        
        # Paginate
        query = query.order_by(desc(Article.is_top), desc(Article.created_at))
        query = query.offset((page - 1) * per_page).limit(per_page)
        
        result = await self.db.execute(query)
        articles = result.scalars().all()
        
        return articles, total
    
    async def get_by_id(self, article_id: int) -> Optional[Article]:
        """Get article by ID."""
        result = await self.db.execute(
            select(Article).where(Article.id == article_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_slug(self, slug: str) -> Optional[Article]:
        """Get article by slug."""
        result = await self.db.execute(
            select(Article).where(Article.slug == slug)
        )
        return result.scalar_one_or_none()

    async def get_by_slug_with_relationships(self, slug: str) -> Optional[Article]:
        """Get article by slug with all relationships loaded."""
        result = await self.db.execute(
            select(Article).options(selectinload(Article.column)).where(Article.slug == slug)
        )
        return result.scalar_one_or_none()
    
    async def create(self, article_data: ArticleCreate, author_id: int) -> Article:
        """Create a new article."""
        article = Article(**article_data.model_dump(), author_id=author_id)
        
        if article.status == "published" and not article.published_at:
            article.published_at = datetime.utcnow()
        
        self.db.add(article)
        await self.db.commit()
        await self.db.refresh(article)
        return article
    
    async def update(self, article_id: int, article_data: ArticleUpdate) -> Optional[Article]:
        """Update an article."""
        article = await self.get_by_id(article_id)
        if not article:
            return None
        
        old_status = article.status
        update_data = article_data.model_dump(exclude_unset=True)
        
        for key, value in update_data.items():
            setattr(article, key, value)
        
        # Set published_at when status changes to published
        if old_status != "published" and article.status == "published":
            article.published_at = datetime.utcnow()
        
        await self.db.commit()
        await self.db.refresh(article)
        return article
    
    async def delete(self, article_id: int) -> bool:
        """Delete an article."""
        article = await self.get_by_id(article_id)
        if not article:
            return False
        
        await self.db.delete(article)
        await self.db.commit()
        return True
    
    async def increment_view_count(self, article_id: int) -> None:
        """Increment article view count."""
        article = await self.get_by_id(article_id)
        if article:
            article.view_count += 1
            await self.db.commit()
    
    async def get_recent(self, limit: int = 5) -> List[Article]:
        """Get recent published articles."""
        result = await self.db.execute(
            select(Article)
            .options(selectinload(Article.column))
            .where(Article.status == "published")
            .order_by(desc(Article.published_at))
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_top(self) -> List[Article]:
        """Get top/pinned articles."""
        result = await self.db.execute(
            select(Article)
            .options(selectinload(Article.column))
            .where(and_(Article.status == "published", Article.is_top == True))
            .order_by(desc(Article.published_at))
        )
        return result.scalars().all()
    
    async def search(self, keyword: str, page: int = 1, per_page: int = 10) -> Tuple[List[Article], int]:
        """Search articles by title or content."""
        search_pattern = f"%{keyword}%"
        
        query = select(Article).where(
            and_(
                Article.status == "published",
                (Article.title.ilike(search_pattern) | Article.content.ilike(search_pattern))
            )
        ).options(selectinload(Article.column))
        
        count_query = select(func.count(Article.id)).where(
            and_(
                Article.status == "published",
                (Article.title.ilike(search_pattern) | Article.content.ilike(search_pattern))
            )
        )
        
        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0
        
        query = query.order_by(desc(Article.published_at))
        query = query.offset((page - 1) * per_page).limit(per_page)
        
        result = await self.db.execute(query)
        articles = result.scalars().all()
        
        return articles, total