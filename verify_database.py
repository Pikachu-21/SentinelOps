
from app.storage.database import Database


def main():
    database = Database()
    database.initialize()

    with database.connect() as connection:
        result = connection.execute(
            "SELECT sqlite_version() AS version"
        ).fetchone()

    print("Database initialized successfully!")
    print(f"SQLite version: {result['version']}")
    print(f"Database location: {database.database_path}")


if __name__ == "__main__":
    main()
