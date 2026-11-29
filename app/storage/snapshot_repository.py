from datetime import datetime

from app.models.snapshot_record import SnapshotRecord
from app.storage.database import Database


class SnapshotRepository:
    def __init__(self, database: Database):
        self.database = database

    def save_snapshot(
        self,
        timestamp: datetime,
        connection=None,
    ) -> int:
        if connection is not None:
            cursor = connection.execute(
                """
                INSERT INTO snapshots (timestamp)
                VALUES (?)
                """,
                (timestamp.isoformat(),),
            )
            return cursor.lastrowid

        with self.database.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO snapshots (timestamp)
                VALUES (?)
                """,
                (timestamp.isoformat(),),
            )

            return cursor.lastrowid

    def get_snapshots(
        self,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
        limit: int = 100,
    ) -> list[SnapshotRecord]:

        if limit <= 0:
            raise ValueError("Limit must be greater than zero")

        query = """
            SELECT snapshot_id, timestamp
            FROM snapshots
        """

        conditions = []
        parameters = []

        if start_time is not None:
            conditions.append("timestamp >= ?")
            parameters.append(start_time.isoformat())

        if end_time is not None:
            conditions.append("timestamp <= ?")
            parameters.append(end_time.isoformat())

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY timestamp DESC, snapshot_id DESC"
        query += " LIMIT ?"
        parameters.append(limit)

        with self.database.connect() as connection:
            rows = connection.execute(
                query,
                parameters,
            ).fetchall()

        return [
            SnapshotRecord(
                snapshot_id=row["snapshot_id"],
                timestamp=datetime.fromisoformat(row["timestamp"]),
            )
            for row in rows
        ]