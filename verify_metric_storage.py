
from app.core.engine import MonitoringEngine
from app.storage.database import Database
from app.storage.metric_repository import MetricRepository


def main():
    database = Database()
    database.initialize()

    engine = MonitoringEngine()
    snapshot = engine.collect_snapshot()

    with database.connect() as connection:
        cursor = connection.execute(
            """
            INSERT INTO snapshots (timestamp)
            VALUES (?)
            """,
            (snapshot.timestamp.isoformat(),),
        )
        snapshot_id = cursor.lastrowid

    repository = MetricRepository(database)

    inserted = repository.save_metrics(
        snapshot_id,
        snapshot.metrics,
    )

    with database.connect() as connection:
        rows = connection.execute(
            """
            SELECT name, value, unit, source, timestamp
            FROM metrics
            WHERE snapshot_id = ?
            ORDER BY metric_id
            """,
            (snapshot_id,),
        ).fetchall()

    print(f"Snapshot ID: {snapshot_id}")
    print(f"Metrics inserted: {inserted}")

    for row in rows:
        print(
            f"{row['name']}: {row['value']:.2f} "
            f"{row['unit']} | source={row['source']} "
            f"| time={row['timestamp']}"
        )


if __name__ == "__main__":
    main()
