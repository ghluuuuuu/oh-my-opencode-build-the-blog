from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, and_
from datetime import datetime, timedelta
from app.models.visit_log import VisitLog


class VisitService:
    """Service for visit logging and statistics."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def log_visit(
        self,
        path: str,
        article_id: int = None,
        ip_address: str = None,
        user_agent: str = None
    ) -> VisitLog:
        """Log a page visit."""
        import hashlib
        ip_hash = hashlib.sha256(ip_address.encode()).hexdigest()[:16] if ip_address else None
        
        visit = VisitLog(
            article_id=article_id,
            path=path,
            ip_hash=ip_hash,
            user_agent=user_agent[:500] if user_agent else None
        )
        self.db.add(visit)
        await self.db.commit()
        await self.db.refresh(visit)
        return visit
    
    async def get_total_visits(self) -> int:
        """Get total visit count."""
        result = await self.db.execute(select(func.count(VisitLog.id)))
        return result.scalar() or 0
    
    async def get_visits_by_date(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get visit counts by date for the last N days."""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # SQLite date function
        result = await self.db.execute(
            select(
                func.strftime("%Y-%m-%d", VisitLog.visited_at).label("date"),
                func.count(VisitLog.id).label("count")
            )
            .where(VisitLog.visited_at >= start_date)
            .group_by(func.strftime("%Y-%m-%d", VisitLog.visited_at))
            .order_by(desc("date"))
        )
        
        return [{"date": row.date, "count": row.count} for row in result.all()]
    
    async def get_popular_articles(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get most visited articles."""
        from app.models.article import Article
        
        result = await self.db.execute(
            select(Article, func.count(VisitLog.id).label("visit_count"))
            .join(VisitLog, VisitLog.article_id == Article.id, isouter=False)
            .where(Article.status == "published")
            .group_by(Article.id)
            .order_by(desc("visit_count"))
            .limit(limit)
        )
        
        articles = []
        for row in result.all():
            article = row[0]
            articles.append({
                "id": article.id,
                "title": article.title,
                "slug": article.slug,
                "view_count": article.view_count,
                "visit_count": row.visit_count
            })
        
        return articles
    
    async def get_popular_paths(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get most visited paths."""
        result = await self.db.execute(
            select(
                VisitLog.path,
                func.count(VisitLog.id).label("count")
            )
            .group_by(VisitLog.path)
            .order_by(desc("count"))
            .limit(limit)
        )
        
        return [{"path": row.path, "count": row.count} for row in result.all()]
    
    async def get_stats_summary(self) -> Dict[str, Any]:
        """Get summary statistics."""
        total = await self.get_total_visits()
        
        # Today's visits
        today = datetime.utcnow().date()
        today_start = datetime.combine(today, datetime.min.time())
        result = await self.db.execute(
            select(func.count(VisitLog.id)).where(VisitLog.visited_at >= today_start)
        )
        today_visits = result.scalar() or 0
        
        # This week's visits
        week_start = datetime.utcnow() - timedelta(days=7)
        result = await self.db.execute(
            select(func.count(VisitLog.id)).where(VisitLog.visited_at >= week_start)
        )
        week_visits = result.scalar() or 0
        
        # This month's visits
        month_start = datetime.utcnow() - timedelta(days=30)
        result = await self.db.execute(
            select(func.count(VisitLog.id)).where(VisitLog.visited_at >= month_start)
        )
        month_visits = result.scalar() or 0
        
        return {
            "total": total,
            "today": today_visits,
            "week": week_visits,
            "month": month_visits
        }
    
    async def cleanup_old_logs(self, days: int = 90) -> int:
        """Remove logs older than specified days."""
        cutoff = datetime.utcnow() - timedelta(days=days)
        result = await self.db.execute(
            select(VisitLog).where(VisitLog.visited_at < cutoff)
        )
        old_logs = result.scalars().all()
        
        for log in old_logs:
            await self.db.delete(log)
        
        await self.db.commit()
        return len(old_logs)