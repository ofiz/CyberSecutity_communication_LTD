from os import getenv
from sqlmodel import Session, SQLModel, create_engine
import time
from sqlalchemy.exc import OperationalError
import db.base

# Example: mysql+pymysql://user:pass@localhost:3306/communication_ltd?charset=utf8mb4
DATABASE_URL = getenv(
    "DATABASE_URL",
    "mysql+pymysql://user:pass@localhost:3306/CommunicationLTD?charset=utf8",
)

def get_sqlite_engine(filename: str):
    sqlite_file_name = filename
    sqlite_url = f"sqlite:///{sqlite_file_name}"
    connect_args = {"check_same_thread": False}
    sqlite_engine = create_engine(sqlite_url, connect_args=connect_args)
    SQLModel.metadata.create_all(sqlite_engine)
    return sqlite_engine


def get_mysql_engine(url: str, username: str, password: str, database: str):
    mysql_url = f"mysql+pymysql://{username}:{password}@{url}/{database}"
    mysql_engine = create_engine(mysql_url, echo=True)
    #SQLModel.metadata.create_all(mysql_engine)
    return mysql_engine

#engine = get_sqlite_engine("../config/database.sqlite")
engine = get_mysql_engine("db:3306", "my_user", "my_password", "CommunicationLTD")


def get_session():
    with Session(engine) as session:
        yield session


def init_db():
    retries = 5
    while retries > 0:
        try:
            SQLModel.metadata.create_all(engine)
            return
        except OperationalError:
            print("DB not ready, retrying...")
            retries -= 1
            time.sleep(5)
    raise RuntimeError("DB not available after retries")
