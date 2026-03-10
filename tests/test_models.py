import pytest
from app.models.user import User
from app.models.column import Column
from app.models.article import Article
from app.models.comment import Comment
from app.models.site_config import SiteConfig
from app.models.visit_log import VisitLog


@pytest.mark.asyncio
async def test_create_user(db_session):
    """Test creating a user."""
    user = User(
        username="testuser",
        password_hash="hashed_password"
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    
    assert user.id is not None
    assert user.username == "testuser"
    assert user.is_active == True


@pytest.mark.asyncio
async def test_create_column(db_session):
    """Test creating a column."""
    column = Column(
        name="Technology",
        slug="technology",
        description="Tech articles"
    )
    db_session.add(column)
    await db_session.commit()
    await db_session.refresh(column)
    
    assert column.id is not None
    assert column.name == "Technology"
    assert column.slug == "technology"


@pytest.mark.asyncio
async def test_nested_columns(db_session):
    """Test nested column relationship."""
    parent = Column(name="Tech", slug="tech")
    db_session.add(parent)
    await db_session.commit()
    await db_session.refresh(parent)
    
    child = Column(name="Python", slug="python", parent_id=parent.id)
    db_session.add(child)
    await db_session.commit()
    await db_session.refresh(child)
    
    assert child.parent_id == parent.id
    assert child.parent.name == "Tech"


@pytest.mark.asyncio
async def test_create_article(db_session):
    """Test creating an article."""
    user = User(username="author", password_hash="hash")
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    
    column = Column(name="News", slug="news")
    db_session.add(column)
    await db_session.commit()
    await db_session.refresh(column)
    
    article = Article(
        title="Test Article",
        slug="test-article",
        content="This is test content.",
        status="draft",
        column_id=column.id,
        author_id=user.id
    )
    db_session.add(article)
    await db_session.commit()
    await db_session.refresh(article)
    
    assert article.id is not None
    assert article.title == "Test Article"
    assert article.status == "draft"
    assert article.view_count == 0


@pytest.mark.asyncio
async def test_article_column_relationship(db_session):
    """Test article-column relationship."""
    user = User(username="author2", password_hash="hash")
    column = Column(name="Life", slug="life")
    db_session.add_all([user, column])
    await db_session.commit()
    await db_session.refresh(user)
    await db_session.refresh(column)
    
    article = Article(
        title="My Life",
        slug="my-life",
        content="Content here",
        author_id=user.id,
        column_id=column.id
    )
    db_session.add(article)
    await db_session.commit()
    await db_session.refresh(article)
    
    assert article.column.name == "Life"


@pytest.mark.asyncio
async def test_create_comment(db_session):
    """Test creating a comment."""
    user = User(username="author3", password_hash="hash")
    article = Article(title="Post", slug="post", content="Content", author_id=1)
    db_session.add_all([user, article])
    await db_session.commit()
    await db_session.refresh(article)
    
    comment = Comment(
        article_id=article.id,
        author_name="Commenter",
        content="Nice article!",
        is_approved=True
    )
    db_session.add(comment)
    await db_session.commit()
    await db_session.refresh(comment)
    
    assert comment.id is not None
    assert comment.author_name == "Commenter"
    assert comment.is_approved == True


@pytest.mark.asyncio
async def test_site_config(db_session):
    """Test site configuration."""
    config = SiteConfig(
        key="site_title",
        value="My Test Blog",
        description="Blog title"
    )
    db_session.add(config)
    await db_session.commit()
    await db_session.refresh(config)
    
    assert config.key == "site_title"
    assert config.value == "My Test Blog"


@pytest.mark.asyncio
async def test_visit_log(db_session):
    """Test visit logging."""
    log = VisitLog(
        path="/article/test",
        ip_hash="abc123"
    )
    db_session.add(log)
    await db_session.commit()
    await db_session.refresh(log)
    
    assert log.id is not None
    assert log.path == "/article/test"