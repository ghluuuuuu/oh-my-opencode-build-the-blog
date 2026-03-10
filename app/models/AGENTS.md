# MODELS DIRECTORY KNOWLEDGE BASE

**Generated:** 2026-03-10
**Commit:** N/A
**Branch:** main

## OVERVIEW
SQLAlchemy database models for the blog platform with standardized patterns.

## STRUCTURE
```
./app/models/
├── base.py          # Base class & mixins
├── article.py       # Article model
├── comment.py       # Comment model
├── user.py          # User/authentication model
├── column.py        # Article categorization (nestable)
├── site_config.py   # Dynamic site configuration
├── visit_log.py     # Analytics tracking
└── __init__.py      # Model exports
```

## WHERE TO LOOK
| Entity | File | Purpose |
|--------|------|---------|
| Base Classes | base.py | TimestampMixin, declarative Base |
| User Management | user.py | Authentication records |
| Content | article.py | Blog post structure |
| Organization | column.py | Hierarchical categories |
| Comments | comment.py | Article discussions |
| Analytics | visit_log.py | Page view tracking |
| Config | site_config.py | Runtime settings storage |

## CONVENTIONS
- Timestamps: All models extend TimestampMixin (created_at, updated_at)
- Foreign Keys: Use `{entity}_id` pattern
- Relationships: Bidirectional with back_populates where needed
- Self-referencing: Use remote_side for parent-child relationships

## ANTI-PATTERNS (THIS PROJECT)
- Direct datetime.datetime imports: Use datetime for timestamps
- Raw SQL queries: Always use ORM
- Inconsistent naming: Follow snake_case table convention
- Missing indexes: Always add indexes to frequently queried fields

## NOTES
- Article ↔ User relationship allows author tracking
- Column hierarchy supports nested categories
- VisitLogs track IP, user_agent for analytics without PII
- SiteConfig uses key-value pattern for easy runtime updates