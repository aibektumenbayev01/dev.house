from contextlib import contextmanager
from sqlalchemy import select, func, text, event
from sqlalchemy.orm import selectinload
from app.database import engine, SessionLocal
from app.models import User, Post, Comment, Tag

def join_sql(session):
    query = text("""
        SELECT p.id, p.title, u.username
        FROM posts AS p
        JOIN users AS u ON u.id = p.user_id
        ORDER BY p.id
    """)

    return session.execute(query).all()


def join_orm(session):
    query = (
        select(Post.id, Post.title, User.username)
        .join(Post.author)
        .order_by(Post.id)
    )

    return session.execute(query).all()

def group_by_sql(session):
    query = text("""
        SELECT u.username, COUNT(p.id) AS post_count
        FROM users AS u
        LEFT JOIN posts AS p ON p.user_id = u.id
        GROUP BY u.id, u.username
        ORDER BY post_count DESC, u.id
    """)

    return session.execute(query).all()


def group_by_orm(session):
    count = func.count(Post.id).label("post_count")

    query = (
        select(User.username, count)
        .outerjoin(User.posts)
        .group_by(User.id, User.username)
        .order_by(count.desc(), User.id)
    )

    return session.execute(query).all()

def top_n_sql(session, n=3):
    query = text("""
        SELECT p.title, COUNT(c.id) AS comment_count
        FROM posts AS p
        LEFT JOIN comments AS c ON c.post_id = p.id
        GROUP BY p.id, p.title
        ORDER BY comment_count DESC, p.id
        LIMIT :n
    """)

    return session.execute(query, {"n": n}).all()


def top_n_orm(session, n=3):
    count = func.count(Comment.id).label("comment_count")

    query = (
        select(Post.title, count)
        .outerjoin(Post.comments)
        .group_by(Post.id, Post.title)
        .order_by(count.desc(), Post.id)
        .limit(n)
    )

    return session.execute(query).all()

def filter_sql(session, tag="python"):
    query = text("""
        SELECT p.id, p.title
        FROM posts AS p
        JOIN post_tags AS pt ON pt.post_id = p.id
        JOIN tags AS t ON t.id = pt.tag_id
        WHERE t.name = :tag
        ORDER BY p.id
    """)

    return session.execute(query, {"tag": tag}).all()


def filter_orm(session, tag="python"):
    query = (
        select(Post.id, Post.title)
        .join(Post.tags)
        .where(Tag.name == tag)
        .order_by(Post.id)
    )

    return session.execute(query).all()

def n_plus_one_sql_bad(session):
    posts = session.execute(text("""
        SELECT id, title
        FROM posts
        ORDER BY id
    """)).all()

    result = []

    for post_id, title in posts:
        comments = session.execute(
            text("""
                SELECT id, content
                FROM comments
                WHERE post_id = :post_id
                ORDER BY id
            """),
            {"post_id": post_id},
        ).all()

        for comment_id, content in comments or [(None, None)]:
            result.append(
                (post_id, title, comment_id, content)
            )

    return result


def n_plus_one_sql_fixed(session):
    query = text("""
        SELECT p.id, p.title, c.id, c.content
        FROM posts AS p
        LEFT JOIN comments AS c ON c.post_id = p.id
        ORDER BY p.id, c.id
    """)

    return session.execute(query).all()

def n_plus_one_orm_bad(session):
    posts = session.scalars(
        select(Post).order_by(Post.id)
    ).all()

    result = []

    for post in posts:
        comments = [
            (comment.id, comment.content)
            for comment in post.comments
        ]

        for comment_id, content in comments or [(None, None)]:
            result.append(
                (post.id, post.title, comment_id, content)
            )

    return result


def n_plus_one_orm_fixed(session):
    query = (
        select(Post)
        .options(selectinload(Post.comments))
        .order_by(Post.id)
    )

    posts = session.scalars(query).all()

    result = []

    for post in posts:
        comments = [
            (comment.id, comment.content)
            for comment in post.comments
        ]

        for comment_id, content in comments or [(None, None)]:
            result.append(
                (post.id, post.title, comment_id, content)
            )

    return result

@contextmanager
def count_queries():
    statements = []

    def listener(
        conn, cursor, statement,
        parameters, context, executemany
    ):
        if statement.lstrip().upper().startswith("SELECT"):
            statements.append(statement)

    event.listen(
        engine,
        "before_cursor_execute",
        listener,
    )

    try:
        yield statements
    finally:
        event.remove(
            engine,
            "before_cursor_execute",
            listener,
        )


def measure(function):
    with SessionLocal() as session:
        with count_queries() as statements:
            result = function(session)

        return [tuple(row) for row in result], len(statements)

def main():
    queries = [
        ("JOIN", join_sql, join_orm),
        ("GROUP BY", group_by_sql, group_by_orm),
        ("TOP-N", top_n_sql, top_n_orm),
        ("FILTER", filter_sql, filter_orm),
        (
            "N+1",
            n_plus_one_sql_fixed,
            n_plus_one_orm_fixed
        ),
    ]

    for name, sql_function, orm_function in queries:
        sql_result, sql_count = measure(sql_function)
        orm_result, orm_count = measure(orm_function)

        print(f"\n--- {name} ---")

        print("SQL:")
        for row in sql_result:
            print(row)

        print("SQLAlchemy:")
        for row in orm_result:
            print(row)

        assert sql_result == orm_result

        print("Results match: OK")

    print("\n--- N+1 BENCHMARK ---")

    sql_bad, sql_bad_count = measure(n_plus_one_sql_bad)
    sql_fixed, sql_fixed_count = measure(n_plus_one_sql_fixed)

    orm_bad, orm_bad_count = measure(n_plus_one_orm_bad)
    orm_fixed, orm_fixed_count = measure(n_plus_one_orm_fixed)

    assert sql_bad == sql_fixed == orm_bad == orm_fixed

    print(f"SQL before: {sql_bad_count}")
    print(f"SQL after: {sql_fixed_count}")

    print(f"ORM before: {orm_bad_count}")
    print(f"ORM after: {orm_fixed_count}")


if __name__ == "__main__":
    main()
