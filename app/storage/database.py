
import sqlite3
import os
from pathlib import Path
from contextlib import contextmanager
from app.storage.schema import SCHEMA


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_DATABASE_PATH = PROJECT_ROOT / "data" / "sentinelops.db"


class Database:
    def __init__(self, database_path=None):
        self.database_path = Path(
            database_path or os.getenv(
                "SENTINELOPS_DB_PATH",
                str(DEFAULT_DATABASE_PATH),
            )
        )

    def initialize(self):
        self.database_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with self.connect() as connection:
            connection.executescript(SCHEMA)

    @contextmanager
    def connect(self):
        connection = sqlite3.connect(
            self.database_path,
            timeout=10,
        )

        connection.row_factory = sqlite3.Row

        connection.execute("PRAGMA foreign_keys = ON")

        try:
            yield connection
            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()
