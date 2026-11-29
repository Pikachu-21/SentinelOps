
from app.models.metric import Metric
from app.storage.database import Database
from datetime import datetime


class MetricRepository:
    def __init__(self, database: Database):
        self.database = database

    def save_metrics(
        self,
        snapshot_id: int,
        metrics: list[Metric],
        connection=None,
    ) -> int:
        if not metrics:
            return 0

        records = [
            (
                snapshot_id,
                metric.name,
                metric.value,
                metric.unit,
                metric.timestamp.isoformat(),
                metric.source,
            )
            for metric in metrics
        ]

        if connection is not None:
            connection.executemany(
                """
                INSERT INTO metrics (
                    snapshot_id,
                    name,
                    value,
                    unit,
                    timestamp,
                    source
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                records,
            )
            return len(records)

        with self.database.connect() as connection:
            connection.executemany(
                """
                INSERT INTO metrics (
                    snapshot_id,
                    name,
                    value,
                    unit,
                    timestamp,
                    source
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                records,
            )

        return len(records)

    
    def get_metrics(
        self,
        metric_name: str | None = None,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
        limit: int = 100,
    ) -> list[Metric]:
        if limit <= 0:
            raise ValueError("Limit must be greater than zero")

        query = """
            SELECT name, value, unit, timestamp, source
            FROM metrics
        """

        conditions = []
        parameters = []

        if metric_name is not None:
            conditions.append("name = ?")
            parameters.append(metric_name)

        if start_time is not None:
            conditions.append("timestamp >= ?")
            parameters.append(start_time.isoformat())

        if end_time is not None:
            conditions.append("timestamp <= ?")
            parameters.append(end_time.isoformat())

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY timestamp ASC, metric_id ASC"
        query += " LIMIT ?"
        parameters.append(limit)

        with self.database.connect() as connection:
            rows = connection.execute(
                query,
                parameters,
            ).fetchall()

        return [
            Metric(
                name=row["name"],
                value=row["value"],
                unit=row["unit"],
                timestamp=datetime.fromisoformat(row["timestamp"]),
                source=row["source"],
            )
            for row in rows
        ]

