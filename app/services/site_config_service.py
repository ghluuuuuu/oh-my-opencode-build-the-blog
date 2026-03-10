from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.site_config import SiteConfig
from app.config import settings


class SiteConfigService:
    """Service for site configuration management."""
    
    DEFAULT_CONFIG = {
        "site_title": settings.SITE_TITLE,
        "site_description": settings.SITE_DESCRIPTION,
        "site_keywords": settings.SITE_KEYWORDS,
        "footer_text": "",
        "posts_per_page": "10",
        "comments_require_approval": "true",
    }
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get(self, key: str) -> Optional[str]:
        """Get a configuration value."""
        result = await self.db.execute(
            select(SiteConfig).where(SiteConfig.key == key)
        )
        config = result.scalar_one_or_none()
        if config:
            return config.value
        return self.DEFAULT_CONFIG.get(key)
    
    async def get_all(self) -> Dict[str, str]:
        """Get all configuration values."""
        result = await self.db.execute(select(SiteConfig))
        configs = result.scalars().all()
        
        config_dict = self.DEFAULT_CONFIG.copy()
        for config in configs:
            config_dict[config.key] = config.value
        
        return config_dict
    
    async def set(self, key: str, value: str, description: Optional[str] = None) -> SiteConfig:
        """Set a configuration value."""
        result = await self.db.execute(
            select(SiteConfig).where(SiteConfig.key == key)
        )
        config = result.scalar_one_or_none()
        
        if config:
            config.value = value
            if description:
                config.description = description
        else:
            config = SiteConfig(key=key, value=value, description=description)
            self.db.add(config)
        
        await self.db.commit()
        await self.db.refresh(config)
        return config
    
    async def update_multiple(self, config_dict: Dict[str, str]) -> None:
        """Update multiple configuration values."""
        for key, value in config_dict.items():
            await self.set(key, value)
    
    async def init_defaults(self) -> None:
        """Initialize default configuration values."""
        for key, value in self.DEFAULT_CONFIG.items():
            existing = await self.get(key)
            if existing is None:
                await self.set(key, value)