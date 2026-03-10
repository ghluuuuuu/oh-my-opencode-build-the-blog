# SERVICES DIRECTORY KNOWLEDGE BASE

**Generated:** 2026-03-10
**Commit:** N/A
**Branch:** main

## OVERVIEW
Business logic layer for the blog platform, separating database operations from API routes.

## STRUCTURE
```
./app/services/
├── auth.py                # Authentication
├── article_service.py     # Article operations 
├── column_service.py      # Category operations
├── comment_service.py     # Comment operations
├── site_config_service.py # Configuration operations
├── visit_service.py       # Analytics operations
└── __init__.py            # Service exports
```

## WHERE TO LOOK
| Functionality | Service | Operations |
|---------------|---------|------------|
| User auth | auth.py | login, password hashing, validation |
| Article CRUD | article_service.py | create, update, delete, get queries |
| Category CRUD | column_service.py | create, update, delete, nested queries |
| Comment management | comment_service.py | create, approve, count |
| Site configuration | site_config_service.py | get, update site settings |
| Analytics | visit_service.py | logging, statistics, popular content |

## CONVENTIONS
- Method naming: get_, create_, update_, delete_, count_, etc.
- Parameter validation: Accept Pydantic schema objects
- Database injection: Use AsyncSession from FastAPI dependency injection
- Error handling: Raise HTTPExceptions appropriately

## ANTI-PATTERNS (THIS PROJECT)
- Direct model access: Use service methods
- Session management: Don't open new session - accept injected ones
- Password handling: Use bcrypt hashing, not plain text

## UNIQUE STYLES
- Services follow a standard get_all/with_pagination pattern
- Most services return model objects that can be converted to Pydantic schemas
- Services implement business logic such as validation rules for articles/comments
- SiteConfigService handles the key-value pattern for dynamic settings