import os

from sqlmodel import Session, SQLModel, create_engine

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///leaderboard.db")

# Neon and most hosts give a URL starting with postgres:// or postgresql://.
# SQLAlchemy needs to be told to use the psycopg driver, so fix the prefix here.
for prefix in ("postgres://", "postgresql://"):
    if DATABASE_URL.startswith(prefix):
        DATABASE_URL = "postgresql+psycopg://" + DATABASE_URL[len(prefix):]

# check_same_thread is a SQLite-only setting; FastAPI may use the connection from several threads
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

# pool_pre_ping checks a connection still works before using it, because
# free databases go to sleep and close idle connections
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
