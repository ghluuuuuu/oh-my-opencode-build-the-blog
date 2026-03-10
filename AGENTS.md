# PROJECT KNOWLEDGE BASE

**Generated:** 2026-03-10
**Commit:** N/A
**Branch:** main

## OVERVIEW
A Python FastAPI-powered blogging platform with admin interface, article management, comments, and visit analytics. Modern async API framework with SQLAlchemy async ORM backing a Jinja2 templated web interface.

## STRUCTURE
```
./
├── app/              # Application package
│   ├── models/       # SQLAlchemy models
│   ├── routes/       # FastAPI routers
│   ├── services/     # Business logic layer
│   ├── schemas/      # Pydantic request/response models
│   ├── database.py   # Database configuration
│   └── config.py     # App settings
├── templates/        # Jinja2 HTML templates 
├── static/           # Asset files
├── tests/            # Test suite
├── main.py           # Application entry point
└── requirements.txt  # Dependencies
```

## WHERE TO LOOK
| Task | Location | Notes |
|------|----------|-------|
| Start app | main.py | Runs uvicorn with reload mode |
| Database models | app/models/ | User, Article, Comment, Column, VisitLog |
| API Routes | app/routes/ | Separate modules for auth, admin, blog, api |
| Business Logic | app/services/ | Auth, Article, Column, Comment, Visit services |
| Data Validation | app/schemas/ | Pydantic models for input/output |
| Templates | templates/ | Admin and blog HTML templates |
| Configuration | app/config.py | Settings with pydantic-settings |

## CODE MAP
| Symbol | Type | Location | Role |
|--------|------|----------|------|
| FastAPI app | Variable | main.py:36 | Main application instance |
| lifespan | Context Manager | main.py:14 | Startup/shutdown handler |
| auth_service | Service | app/services/auth.py | Authentication logic |
| ArticleService | Class | app/services/article_service.py | Article CRUD operations |
| User/Article/Comment | Models | app/models/ | Database entities |
| article_router/blog_router | Routers | app/routes/ | FastAPI route groups |

## CONVENTIONS
- Async-first: All DB operations use async/await with SQLAlchemy 2.0
- Service layer: Business logic abstracted in app/services/
- Pydantic schemas: All request/response validation
- TimestampMixin: Consistent time-tracking across models
- Slug-based URLs: Articles and columns use url-friendly slugs
- Role-based access: Require_admin decorator for protected endpoints

## ANTI-PATTERNS (THIS PROJECT)
- No raw SQL execution - always use SQLAlchemy ORM
- No direct DB accesses - goes through services layer
- No inline passwords - use config for credentials
- No synchronous DB calls in async context

## UNIQUE STYLES
- Admin dashboard with statistics
- Nested category support (columns support parent-child relations)
- Visit analytics tracking
- Markdown content editor integration
- Responsive admin UI

## COMMANDS
```bash
# Start development server
python main.py

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest tests/

# Format code
black .
```

## NOTES
- SQLite dev database in "blog.db" by default 
- Default admin: admin/admin123 (changes in production config)
- No explicit migration setup but alembic in requirements.txt
- Uses Jinja2 templates for main site, API endpoints for mobile/web clients