from sqlalchemy import select
from app.database import SessionLocal
from app.models import User, Post, Comment, Tag
def seed():
    with SessionLocal.begin() as session:
        if any(
            session.scalar(select(model.id).limit(1)) is not None
            for model in (User, Post, Comment, Tag)
        ):
            print("Database is not empty. Seed skipped.")
            return

        alice = User(
            id=1, username="alice", email="alice@example.com"
        )

        bob = User(
            id=2, username="bob", email="bob@example.com"
        )

        carol = User(
            id=3, username="carol", email="carol@example.com"
        )

        dan = User(
            id=4, username="dan", email="dan@example.com"
        )

        python = Tag(id=1, name="python")
        backend = Tag(id=2, name="backend")
        sql = Tag(id=3, name="sql")
        testing = Tag(id=4, name="testing")

        posts = [
            Post(
                id=1,
                title="Python Basics",
                content="Variables and functions.",
                author=alice,
                tags=[python],
            ),
            Post(
                id=2,
                title="FastAPI Guide",
                content="Building HTTP APIs.",
                author=alice,
                tags=[python, backend],
            ),
            Post(
                id=3,
                title="SQL JOINs",
                content="Combining related tables.",
                author=bob,
                tags=[sql, backend],
            ),
            Post(
                id=4,
                title="Unit Testing",
                content="Testing backend code.",
                author=carol,
                tags=[python, testing],
            ),
            Post(
                id=5,
                title="Database Design",
                content="Keys and relations.",
                author=bob,
                tags=[sql],
            ),
        ]

        comments = [
            Comment(
                id=1, author=bob, post=posts[0],
                content="Clear examples!"
            ),
            Comment(
                id=2, author=carol, post=posts[0],
                content="Thanks!"
            ),
            Comment(
                id=3, author=carol, post=posts[1],
                content="Useful guide."
            ),
            Comment(
                id=4, author=bob, post=posts[1],
                content="Great API example."
            ),
            Comment(
                id=5, author=dan, post=posts[1],
                content="Very helpful."
            ),
            Comment(
                id=6, author=alice, post=posts[2],
                content="Good explanation."
            ),
        ]

        session.add_all([
            alice, bob, carol, dan,
            *posts,
            *comments,
        ])

    print("Database seeded successfully!")


if __name__ == "__main__":
    seed()