from fastapi import APIRouter, Request, Depends, Form, HTTPException, status
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.services.auth import AuthService
from app.config import settings
from typing import Optional

router = APIRouter(prefix="/admin/auth", tags=["auth"])
templates = Jinja2Templates(directory="templates")


async def get_current_admin(request: Request, db: AsyncSession = Depends(get_db)) -> Optional[dict]:
    """Get current admin user from session."""
    token = request.cookies.get("admin_token")
    if not token:
        return None
    
    auth_service = AuthService(db)
    payload = auth_service.decode_token(token)
    
    if not payload:
        return None
    
    username = payload.get("sub")
    if not username:
        return None
    
    user = await auth_service.get_user_by_username(username)
    if not user or not user.is_active:
        return None
    
    return {"id": user.id, "username": user.username}


async def require_admin(request: Request, db: AsyncSession = Depends(get_db)) -> dict:
    """Require admin authentication."""
    admin = await get_current_admin(request, db)
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_302_FOUND,
            headers={"Location": "/admin/auth/login"}
        )
    return admin


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Render login page."""
    return templates.TemplateResponse("admin/login.html", {"request": request})


@router.post("/login", response_class=HTMLResponse)
async def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    """Handle login form submission."""
    auth_service = AuthService(db)
    user = await auth_service.authenticate_user(username, password)
    
    if not user:
        return templates.TemplateResponse(
            "admin/login.html",
            {"request": request, "error": "用户名或密码错误"}
        )
    
    # Create token
    token = auth_service.create_access_token(data={"sub": user.username})
    
    response = RedirectResponse(url="/admin", status_code=status.HTTP_302_FOUND)
    response.set_cookie(
        key="admin_token",
        value=token,
        httponly=True,
        max_age=settings.SESSION_EXPIRE_HOURS * 3600,
        samesite="lax"
    )
    
    return response


@router.get("/logout")
async def logout():
    """Handle logout."""
    response = RedirectResponse(url="/admin/auth/login", status_code=status.HTTP_302_FOUND)
    response.delete_cookie("admin_token")
    return response