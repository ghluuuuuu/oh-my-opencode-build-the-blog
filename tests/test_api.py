import pytest
from httpx import AsyncClient
from app.services.auth import AuthService
from app.models.user import User


@pytest.mark.asyncio
async def test_register_routes(client: AsyncClient):
    """Test that routes are registered."""
    response = await client.get("/")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_api_columns_list(client: AsyncClient, db_session):
    """Test listing columns via API."""
    response = await client.get("/api/columns")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_api_articles_list(client: AsyncClient):
    """Test listing articles via API."""
    response = await client.get("/api/articles")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_api_create_column(client: AsyncClient):
    """Test creating column via API."""
    response = await client.post(
        "/api/columns",
        json={
            "name": "Test Column",
            "slug": "test-column"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Column"


@pytest.mark.asyncio
async def test_api_create_article(client: AsyncClient, db_session):
    """Test creating article via API."""
    # First create a column
    await client.post(
        "/api/columns",
        json={"name": "Tech", "slug": "tech"}
    )
    
    response = await client.post(
        "/api/articles",
        json={
            "title": "Test Article",
            "slug": "test-article-api",
            "content": "Test content for article",
            "status": "draft"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Article"


@pytest.mark.asyncio
async def test_api_create_comment(client: AsyncClient, db_session):
    """Test creating comment via API."""
    # Create article first
    await client.post(
        "/api/articles",
        json={
            "title": "Comment Test",
            "slug": "comment-test",
            "content": "Content"
        }
    )
    
    response = await client.post(
        "/api/comments",
        json={
            "article_id": 1,
            "author_name": "Test User",
            "content": "Great article!"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["author_name"] == "Test User"


@pytest.mark.asyncio
async def test_api_get_config(client: AsyncClient):
    """Test getting site config."""
    response = await client.get("/api/config")
    assert response.status_code == 200