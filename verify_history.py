
from app.core.engine import MonitoringEngine
from app.storage.database import Database
from app.storage.metric_repository import MetricRepository
from app.storage.process_repository import ProcessRepository
from app.storage.snapshot_repository import SnapshotRepository
from app.storage.snapshot_persistence_service import (
    SnapshotPersistenceService,
)


def main():
    database = Database()
    database.initialize()

    snapshot_repository = SnapshotRepository(database)
    metric_repository = MetricRepository(database)
    process_repository = ProcessRepository(database)

    persistence_service = SnapshotPersistenceService(database)

    engine = MonitoringEngine()
    snapshot = engine.collect_snapshot()

    result = persistence_service.save_snapshot(snapshot)

    print("\n=== SENTINELOPS HISTORICAL DATA VERIFICATION ===")

    print(f"\nCreated snapshot: {result.snapshot_id}")
    print(f"Metrics persisted: {result.metrics_saved}")
    print(f"Processes persisted: {result.processes_saved}")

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
        snapshot_id=result.snapshot_id,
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
