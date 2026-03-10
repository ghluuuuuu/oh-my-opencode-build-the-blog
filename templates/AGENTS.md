# TEMPLATES DIRECTORY KNOWLEDGE BASE

**Generated:** 2026-03-10
**Commit:** N/A
**Branch:** main

## OVERVIEW
Jinja2 templates providing server-rendered HTML views for admin and public interfaces.

## STRUCTURE
```
./templates/
├── admin/        # Administration interface
│   ├── base.html      # Admin layout
│   ├── dashboard.html # Stats and overview
│   ├── articles.html  # Article listing
│   ├── article_form.html # Create/edit forms
│   ├── columns.html   # Category management
│   ├── column_form.html # Category forms
│   ├── comments.html  # Comment moderation
│   ├── login.html     # Admin login
│   ├── settings.html  # Site configuration
│   └── statistics.html # Analytics dashboard
└── blog/         # Public blog frontend
    ├── base.html      # Public layout foundation
    ├── index.html     # Home page
    ├── article.html   # Individual article view
    └── (possibly more pages for columns, archive, etc.)
```

## WHERE TO LOOK
| Functionality | Templates | Purpose |
|---------------|-----------|---------|
| Admin layout | admin/base.html | Shared admin navigation and styling |
| Content management | admin/articles.html, article_form.html | Article CRUD interface |
| Category management | admin/columns.html, column_form.html | Column/category interface |
| Moderation | admin/comments.html | Comment approval/rejection |
| Site config | admin/settings.html | Dynamic site parameters |
| Dashboards | admin/dashboard.html, admin/statistics.html | Overview and analytics |

## CONVENTIONS
- Base inheritance: Use {% extends "template.html" %} pattern
- Context injection: All templates receive site_config dict
- Bootstrap/CSS: Likely unified styling approach
- Form templates: Share submit/revert patterns

## ANTI-PATTERNS (THIS PROJECT)
- Raw SQL in templates: Don't embed database logic in Jinja
- Session bypass: Use standard authentication flows
- Hardcoded site info: Use site_config context values

## UNIQUE STYLES
- Admin templates heavily rely on site_config for dynamic titles/branding
- Likely responsive UI suitable for blog administration
- Standardized admin UI patterns across all management sections