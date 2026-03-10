# APP DIRECTORY KNOWLEDGE BASE

**Generated:** 2026-03-10
**Commit:** N/A
**Branch:** main

## OVERVIEW
Main application package housing core business logic and data layer for the FastAPI blog platform.

## STRUCTURE
```
./app/
├── models/       # SQLAlchemy database models
├── routes/       # FastAPI route handlers
├── schemas/      # Pydantic validation schemas
├── services/     # Business logic services
├── database.py   # Async database setup
├── config.py     # Application configuration
└── __init__.py   # Package exports
```

## WHERE TO LOOK
| Task | Location | Notes |
|------|----------|-------|
| DB Setup | database.py | AsyncSession, engine configuration |
| App Config | config.py | Settings via pydantic-settings |
| Database Models | models/ | User, Article, Comment, Column, SiteConfig, VisitLog |
| API Endpoints | routes/ | Auth, Admin, Blog, API routers |
| Request Schemas | schemas/ | Pydantic models for validation |
| Business Logic | services/ | CRUD operations, authentication, etc. |

## CONVENTIONS
- Async methods: All database interactions use async/await pattern
- Service Layer: Business logic separated from route handlers
- Pydantic Integration: Request/response data validated with schemas
- Session Management: Depends on FastAPI dependency injection

## ANTI-PATTERNS (THIS PROJECT)
- Direct route-to-model access: Always go through service layer
- Sync database calls: Must use async methods only
- Hardcoded auth: Use require_admin decorator

## NOTES
- Every service follows the same pattern: CRUD operations with Session injection
- Services handle authorization decisions internally when needed
- All models inherit from Base and often use TimestampMixin
- Routes aggregate services and inject database sessions via dependency