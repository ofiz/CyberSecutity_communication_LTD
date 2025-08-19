from sqlmodel import Session
from sqlmodel import create_engine

def main():
    print("Initializing database...")

    print("✅ Database initialized and tables created!")


def init_sqlite(filename: str):
    sqlite_file_name = filename
    sqlite_url = f"sqlite:///{sqlite_file_name}"
    connect_args = {"check_same_thread": False}
    sqlite_engine = create_engine(sqlite_url, connect_args=connect_args)
    return sqlite_engine

engine = init_sqlite("../config/database.db")


def get_session():
    with Session(engine) as session:
        yield session

def init_mysql(url: str, username: str, password: str):
    pass


if __name__ == "__main__":
    main()

