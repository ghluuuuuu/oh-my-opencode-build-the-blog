from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class SiteConfigBase(BaseModel):
    key: str = Field(..., min_length=1, max_length=100)
    value: Optional[str] = None
    description: Optional[str] = None


class SiteConfigUpdate(BaseModel):
    value: str


class SiteConfigResponse(SiteConfigBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class SiteSettings(BaseModel):
    site_title: str = "My Blog"
    site_description: str = ""
    site_keywords: str = ""
    footer_text: str = ""