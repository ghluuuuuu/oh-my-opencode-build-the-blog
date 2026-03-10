# ROUTES DIRECTORY KNOWLEDGE BASE

**Generated:** 2026-03-10
**Commit:** N/A
**Branch:** main

## OVERVIEW
FastAPI route handlers organizing endpoints by functionality with proper dependency injection.

## STRUCTURE
```
./app/routes/
├── auth.py      # Authentication endpoints
├── admin.py     # Admin panel endpoints  
├── blog.py      # Public blog endpoints
├── api.py       # API endpoints (likely for client apps)
└── __init__.py  # Router aggregation
```

## WHERE TO LOOK
| Functionality | Router | Main Endpoints |
|---------------|--------|----------------|
| Auth | auth.py | login, logout, require_admin |
| Admin panel | admin.py | dashboard, articles, comments, columns, settings, stats |
| Public blog | blog.py | home, article detail, column views, search |
| API | api.py | Likely JSON API for mobile/front-end |

## CONVENTIONS
- Router prefixes: Use consistent prefixes (admin/*, auth/*, etc.)
- Dependencies: Use Depends() for database sessions and authentication 
- Template responses: Use proper Jinja2 template rendering in admin area
- Form handling: Extract form data with Form(...) annotations

## ANTI-PATTERNS (THIS PROJECT)
- Direct model access: Always go through services
- Session bypass: Don't skip authentication on restricted routes
- Hardcoded redirects: Use consistent admin URL patterns

## UNIQUE STYLES
- Heavy use of Form(...) extraction for traditional web forms
- Pagination built into controllers (page, per_page parameters)
- Template contexts include site config throughout
- Error handlers centralized in main module but referenced in routes