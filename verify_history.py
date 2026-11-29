
from datetime import datetime, timezone

from app.core.engine import MonitoringEngine
from app.storage.database import Database
from app.storage.metric_repository import MetricRepository
from app.storage.process_repository import ProcessRepository
from app.storage.snapshot_repository import SnapshotRepository


def main():
    database = Database()
    database.initialize()

    snapshot_repository = SnapshotRepository(database)
    metric_repository = MetricRepository(database)
    process_repository = ProcessRepository(database)

    engine = MonitoringEngine()
    snapshot = engine.collect_snapshot()

    snapshot_id = snapshot_repository.save_snapshot(
        snapshot.timestamp
    )

    metric_count = metric_repository.save_metrics(
        snapshot_id,
        snapshot.metrics,
    )

    process_count = process_repository.save_processes(
        snapshot_id,
        snapshot.processes,
    )

    print("\n=== SENTINELOPS HISTORICAL DATA VERIFICATION ===")

    print(f"\nCreated snapshot: {snapshot_id}")
    print(f"Metrics persisted: {metric_count}")
    print(f"Processes persisted: {process_count}")

    print("\n--- Recent Snapshots ---")

    snapshots = snapshot_repository.get_snapshots(limit=5)

    for record in snapshots:
        print(
            f"ID: {record.snapshot_id} | "
            f"Timestamp: {record.timestamp}"
        )

    print("\n--- Retrieved Metrics ---")

    metrics = metric_repository.get_metrics(limit=10)

    for metric in metrics:
        print(
            f"{metric.name}: {metric.value} "
            f"{metric.unit} | {metric.timestamp}"
        )

    print("\n--- Retrieved Processes ---")

    processes = process_repository.get_processes(
        snapshot_id=snapshot_id,
        limit=10,
    )

    for process in processes:
        print(
            f"PID: {process.pid} | "
            f"Name: {process.name} | "
            f"CPU: {process.cpu_percent}% | "
            f"Memory: {process.memory_mb} MB"
        )


if __name__ == "__main__":
    main()
