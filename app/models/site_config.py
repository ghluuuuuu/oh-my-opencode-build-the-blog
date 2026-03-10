from sqlalchemy import Column, Integer, String, Text
from app.models.base import Base, TimestampMixin


class SiteConfig(Base, TimestampMixin):
    """Site configuration model for settings."""
    __tablename__ = "site_config"
    
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, index=True, nullable=False)
    value = Column(Text, nullable=True)
    description = Column(String(500), nullable=True)
    
    def __repr__(self):
        return f"<SiteConfig(key='{self.key}', value='{self.value}')>"