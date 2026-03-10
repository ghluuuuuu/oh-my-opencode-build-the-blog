import pytest
from httpx import AsyncClient
from app.services.auth import AuthService


@pytest.mark.asyncio
async def test_login_page(client: AsyncClient):
    """Test login page renders."""
    response = await client.get("/admin/auth/login")
    assert response.status_code == 200
    assert "登录" in response.text


@pytest.mark.asyncio
async def test_homepage(client: AsyncClient):
    """Test homepage renders."""
    response = await client.get("/")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_search_page(client: AsyncClient):
    """Test search page."""
    response = await client.get("/search?q=test")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_404_page(client: AsyncClient):
    """Test 404 page."""
    response = await client.get("/nonexistent-page")
    assert response.status_code == 404