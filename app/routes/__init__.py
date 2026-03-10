# Routes package
from app.routes.auth import router as auth_router
from app.routes.admin import router as admin_router
from app.routes.blog import router as blog_router
from app.routes.api import router as api_router

__all__ = ["auth_router", "admin_router", "blog_router", "api_router"]