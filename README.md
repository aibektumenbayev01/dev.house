
# Blog Database

Практическое задание DevHouse Backend Mentorship.

## Technologies

- Python 3.12
- SQLite
- SQLAlchemy 2.0
- Alembic
- uv

## ER Diagram

```mermaid
erDiagram
    USERS ||--o{ POSTS : writes
    USERS ||--o{ COMMENTS : writes
    POSTS ||--o{ COMMENTS : contains
    POSTS ||--o{ POST_TAGS : has
    TAGS ||--o{ POST_TAGS : belongs

    USERS {
        int id PK
        string username UK
        string email UK
    }

    POSTS {
        int id PK
        int user_id FK
        string title
        text content
    }

    COMMENTS {
        int id PK
        int user_id FK
        int post_id FK
        text content
    }

    TAGS {
        int id PK
        string name UK
    }

    POST_TAGS {
        int post_id PK, FK
        int tag_id PK, FK
    }
```

## Relationships

One-to-Many:
- User -> Posts
- User -> Comments
- Post -> Comments

Many-to-Many:
- Posts <-> Tags through post_tags

## Installation

```bash
uv sync
uv run alembic upgrade head
uv run python -m app.seed
uv run python -m app.queries
```

## SQL Queries

Each query is implemented twice:
using raw SQL and SQLAlchemy ORM.

1. JOIN — posts and their authors.
2. GROUP BY — number of posts per user.
3. TOP-N — most commented posts.
4. Filtering — posts with a specific tag.
5. N+1 — loading posts and their comments.

Implementations: [app/queries.py](app/queries.py).

## N+1 Optimization

| Implementation | Before | After |
|---|---:|---:|
| Raw SQL | 6 | 1 |
| SQLAlchemy | 6 | 2 |

Raw SQL optimization uses LEFT JOIN.

SQLAlchemy optimization uses selectinload.

All five SQL and ORM query results are compared
using assertions.

## Query Results

See the complete execution results in
[results.txt](results.txt).
