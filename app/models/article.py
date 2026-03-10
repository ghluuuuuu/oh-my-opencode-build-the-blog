from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, Enum
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin
import enum


class ArticleStatus(enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"


class Article(Base, TimestampMixin):
    """Article/Post model."""
    __tablename__ = "articles"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    slug = Column(String(200), unique=True, index=True, nullable=False)
    summary = Column(Text, nullable=True)
    content = Column(Text, nullable=False)
    cover_image = Column(String(500), nullable=True)
    status = Column(String(20), default="draft", nullable=False)
    column_id = Column(Integer, ForeignKey("columns.id"), nullable=True)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    view_count = Column(Integer, default=0, nullable=False)
    is_top = Column(Boolean, default=False, nullable=False)
    published_at = Column(DateTime, nullable=True)
    
    # Relationships
    column = relationship("Column", back_populates="articles")
    author = relationship("User", backref="articles")
    comments = relationship("Comment", back_populates="article", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Article(id={self.id}, title='{self.title}', status='{self.status}')>"
    
    @property
    def approved_comments_count(self):
        return len([c for c in self.comments if c.is_approved])