from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin


class Column(Base, TimestampMixin):
    """Column/Category model for organizing articles."""
    __tablename__ = "columns"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    slug = Column(String(100), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    parent_id = Column(Integer, ForeignKey("columns.id"), nullable=True)
    sort_order = Column(Integer, default=0, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Self-referential relationship for nested columns
    parent = relationship("Column", remote_side=[id], backref="children")
    articles = relationship("Article", back_populates="column", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Column(id={self.id}, name='{self.name}')>"