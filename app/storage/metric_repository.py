
from app.models.metric import Metric
from app.storage.database import Database


class MetricRepository:
    def __init__(self, database: Database):
        self.database = database

    def save_metrics(
        self,
        snapshot_id: int,
        metrics: list[Metric],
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
