from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin


class Comment(Base, TimestampMixin):
    """Comment model for articles."""
    __tablename__ = "comments"
    
    id = Column(Integer, primary_key=True, index=True)
    article_id = Column(Integer, ForeignKey("articles.id"), nullable=False)
    author_name = Column(String(100), nullable=False)
    author_email = Column(String(100), nullable=True)
    content = Column(Text, nullable=False)
    is_approved = Column(Boolean, default=False, nullable=False)
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(String(500), nullable=True)
    
    # Relationships
    article = relationship("Article", back_populates="comments")
    
    def __repr__(self):
        return f"<Comment(id={self.id}, author='{self.author_name}', approved={self.is_approved})>"