import pytest
from app.services.auth import AuthService
from app.services.column_service import ColumnService
from app.services.article_service import ArticleService
from app.services.comment_service import CommentService
from app.services.site_config_service import SiteConfigService
from app.models.user import User
from app.schemas.column import ColumnCreate
from app.schemas.article import ArticleCreate
from app.schemas.comment import CommentCreate


@pytest.mark.asyncio
async def test_auth_service_password_hash():
    """Test password hashing."""
    password = "testpassword123"
    hashed = AuthService.get_password_hash(password)
    
    assert hashed != password
    assert AuthService.verify_password(password, hashed) == True
    assert AuthService.verify_password("wrongpassword", hashed) == False


@pytest.mark.asyncio
async def test_auth_service_token():
    """Test JWT token creation and validation."""
    data = {"sub": "testuser"}
    token = AuthService.create_access_token(data)
    
    decoded = AuthService.decode_token(token)
    assert decoded is not None
    assert decoded["sub"] == "testuser"


@pytest.mark.asyncio
async def test_column_service_create(db_session):
    """Test column service create."""
    service = ColumnService(db_session)
    column_data = ColumnCreate(name="Tech", slug="tech")
    
    column = await service.create(column_data)
    
    assert column.id is not None
    assert column.name == "Tech"
    
    # Check duplicate slug
    with pytest.raises(Exception):
        await service.create(ColumnCreate(name="Tech2", slug="tech"))


@pytest.mark.asyncio
async def test_column_service_get(db_session):
    """Test column service get methods."""
    service = ColumnService(db_session)
    
    # Create column
    await service.create(ColumnCreate(name="Python", slug="python"))
    
    # Get by slug
    column = await service.get_by_slug("python")
    assert column is not None
    assert column.name == "Python"
    
    # Get all
    columns = await service.get_all()
    assert len(columns) == 1


@pytest.mark.asyncio
async def test_article_service(db_session):
    """Test article service."""
    # Setup
    user = User(username="author", password_hash="hash")
    db_session.add(user)
    await db_session.commit()
    
    article_service = ArticleService(db_session)
    column_service = ColumnService(db_session)
    
    # Create column
    column = await column_service.create(ColumnCreate(name="News", slug="news"))
    
    # Create article
    article_data = ArticleCreate(
        title="Test Article",
        slug="test-article",
        content="Content here",
        column_id=column.id
    )
    article = await article_service.create(article_data, user.id)
    
    assert article.id is not None
    assert article.status == "draft"
    
    # Publish article
    from app.schemas.article import ArticleUpdate
    updated = await article_service.update(article.id, ArticleUpdate(status="published"))
    assert updated.status == "published"
    assert updated.published_at is not None


@pytest.mark.asyncio
async def test_comment_service(db_session):
    """Test comment service."""
    # Setup
    user = User(username="author2", password_hash="hash")
    db_session.add(user)
    await db_session.commit()
    
    article_service = ArticleService(db_session)
    article = await article_service.create(
        ArticleCreate(title="Post", slug="post", content="Content"),
        user.id
    )
    
    comment_service = CommentService(db_session)
    
    # Create comment
    comment_data = CommentCreate(
        article_id=article.id,
        author_name="Commenter",
        content="Nice post!"
    )
    comment = await comment_service.create(comment_data)
    
    assert comment.id is not None
    assert comment.is_approved == False
    
    # Approve comment
    approved = await comment_service.approve(comment.id)
    assert approved.is_approved == True


@pytest.mark.asyncio
async def test_site_config_service(db_session):
    """Test site config service."""
    service = SiteConfigService(db_session)
    
    # Set config
    await service.set("site_title", "Test Blog")
    
    # Get config
    value = await service.get("site_title")
    assert value == "Test Blog"
    
    # Get all
    all_config = await service.get_all()
    assert "site_title" in all_config
    assert all_config["site_title"] == "Test Blog"