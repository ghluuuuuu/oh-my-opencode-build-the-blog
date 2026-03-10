from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from app.models.base import Base
from datetime import datetime


class VisitLog(Base):
    """Visit log model for statistics."""
    __tablename__ = "visit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    article_id = Column(Integer, ForeignKey("articles.id"), nullable=True)
    path = Column(String(500), nullable=False)
    ip_hash = Column(String(64), nullable=True)
    user_agent = Column(String(500), nullable=True)
    visited_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    def __repr__(self):
        return f"<VisitLog(id={self.id}, path='{self.path}')>"