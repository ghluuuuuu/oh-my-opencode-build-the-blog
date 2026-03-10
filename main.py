from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager
import os

from app.config import settings
from app.database import init_db, AsyncSessionLocal
from app.services.auth import AuthService
from app.services.site_config_service import SiteConfigService
from app.routes import auth_router, admin_router, blog_router, api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    await init_db()
    
    # Create default admin user
    async with AsyncSessionLocal() as db:
        auth_service = AuthService(db)
        await auth_service.create_default_admin()
        
        # Initialize default site config
        site_config_service = SiteConfigService(db)
        await site_config_service.init_defaults()
    
    yield
    
    # Shutdown
    pass


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    debug=settings.DEBUG
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Include routers
app.include_router(blog_router)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(api_router)


# Custom exception handlers
from fastapi.responses import HTMLResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Handle HTTP exceptions."""
    if exc.status_code == 404:
        templates = Jinja2Templates(directory="templates")
        return templates.TemplateResponse(
            "blog/404.html",
            {"request": request, "site_title": settings.SITE_TITLE},
            status_code=404
        )
    return HTMLResponse(content=f"<h1>{exc.status_code}: {exc.detail}</h1>", status_code=exc.status_code)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )