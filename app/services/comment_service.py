from typing import List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from app.models.comment import Comment
from app.schemas.comment import CommentCreate, CommentUpdate


class CommentService:
    """Service for comment management."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_all(
        self,
        page: int = 1,
        per_page: int = 20,
        article_id: Optional[int] = None,
        is_approved: Optional[bool] = None
    ) -> Tuple[List[Comment], int]:
        """Get paginated comments."""
        query = select(Comment)
        
        if article_id:
            query = query.where(Comment.article_id == article_id)
        if is_approved is not None:
            query = query.where(Comment.is_approved == is_approved)
        
        # Count total
        count_query = select(func.count(Comment.id))
        if article_id:
            count_query = count_query.where(Comment.article_id == article_id)
        if is_approved is not None:
            count_query = count_query.where(Comment.is_approved == is_approved)
        
        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Paginate
        query = query.order_by(desc(Comment.created_at))
        query = query.offset((page - 1) * per_page).limit(per_page)
        
        result = await self.db.execute(query)
        comments = list(result.scalars().all())
        
        return comments, total
    
    async def get_approved_by_article(self, article_id: int) -> List[Comment]:
        """Get approved comments for an article."""
        result = await self.db.execute(
            select(Comment)
            .where(Comment.article_id == article_id, Comment.is_approved == True)
            .order_by(Comment.created_at)
        )
        return list(result.scalars().all())
    
    async def get_by_id(self, comment_id: int) -> Optional[Comment]:
        """Get comment by ID."""
        result = await self.db.execute(
            select(Comment).where(Comment.id == comment_id)
        )
        return result.scalar_one_or_none()
    
    async def create(
        self,
        comment_data: CommentCreate,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> Comment:
        """Create a new comment."""
        import hashlib
        ip_hash = hashlib.sha256(ip_address.encode()).hexdigest()[:16] if ip_address else None
        
        comment = Comment(
            **comment_data.model_dump(),
            ip_address=ip_hash,
            user_agent=user_agent
        )
        self.db.add(comment)
        await self.db.commit()
        await self.db.refresh(comment)
        return comment
    
    async def update(self, comment_id: int, comment_data: CommentUpdate) -> Optional[Comment]:
        """Update a comment (approve/reject)."""
        comment = await self.get_by_id(comment_id)
        if not comment:
            return None
        
        update_data = comment_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(comment, key, value)
        
        await self.db.commit()
        await self.db.refresh(comment)
        return comment
    
    async def approve(self, comment_id: int) -> Optional[Comment]:
        """Approve a comment."""
        return await self.update(comment_id, CommentUpdate(is_approved=True))
    
    async def reject(self, comment_id: int) -> Optional[Comment]:
        """Reject/unapprove a comment."""
        return await self.update(comment_id, CommentUpdate(is_approved=False))
    
    async def delete(self, comment_id: int) -> bool:
        """Delete a comment."""
        comment = await self.get_by_id(comment_id)
        if not comment:
            return False
        
        await self.db.delete(comment)
        await self.db.commit()
        return True
    
    async def count_pending(self) -> int:
        """Count pending comments awaiting moderation."""
        result = await self.db.execute(
            select(func.count(Comment.id)).where(Comment.is_approved == False)
        )
        return result.scalar() or 0
    
    async def count_all(self) -> int:
        """Count all comments."""
        result = await self.db.execute(select(func.count(Comment.id)))
        return result.scalar() or 0