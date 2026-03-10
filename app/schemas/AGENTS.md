# SCHEMAS DIRECTORY KNOWLEDGE BASE

**Generated:** 2026-03-10
**Commit:** N/A
**Branch:** main

## OVERVIEW
Pydantic schemas validating request/response data and defining API contracts for the blog application.

## STRUCTURE
```
./app/schemas/
├── user.py        # User authentication & profile schemas
├── article.py     # Article creation, update, and display schemas  
├── comment.py     # Comment validation schemas
├── column.py      # Category structure schemas
├── site_config.py # Configuration value schemas
└── __init__.py    # Schema exports
```

## WHERE TO LOOK
| Data Type | Schemas | Purpose |
|-----------|---------|---------|
| User data | user.py | Login, creation, validation |
| Article data | article.py | Create/update payloads, response formats |
| Comment data | comment.py | Submission validation, response formatting |
| Category data | column.py | Create/update payloads for categories |
| Site config | site_config.py | Key-value pair validation |

## CONVENTIONS
- Input validation: Use Pydantic's Field() with constraints
- Response formatting: Have separate schemas or flags for output
- ORM integration: Use from_orm methods where needed
- Nullable fields: Use Optional[type] or default values

## ANTI-PATTERNS (THIS PROJECT)
- Overly permissive validation: Use Field constraints
- Missing required fields: Don't allow empty validation
- No schema reuse: Share common field definitions

## UNIQUE STYLES
- Schemas likely designed for form processing needs in traditional web app
- Separate create vs update schemas with appropriate optional fields
- Consistent naming patterns for related operations
- Validation that aligns with database constraints