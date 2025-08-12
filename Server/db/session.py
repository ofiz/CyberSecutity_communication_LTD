import os
from sqlmodel import Session, SQLModel, create_engine

# Example: mysql+pymysql://user:pass@localhost:3306/communication_ltd?charset=utf8mb4
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://user:pass@localhost:3306/communication_ltd?charset=utf8mb4",
)

engine = create_engine(
    DATABASE_URL,
    echo=os.getenv("SQL_ECHO", "false").lower() == "true",
    pool_pre_ping=True,
    pool_recycle=3600,
)


def get_session():
    with Session(engine) as session:
        yield session


def init_db():
    # Optional: if you prefer Alembic, do not call this in production.
    SQLModel.metadata.create_all(engine)