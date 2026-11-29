
from dataclasses import dataclass

from app.models.snapshot import SystemSnapshot
from app.storage.database import Database
from app.storage.metric_repository import MetricRepository
from app.storage.process_repository import ProcessRepository
from app.storage.snapshot_repository import SnapshotRepository


@dataclass(frozen=True)
class SnapshotPersistenceResult:
    snapshot_id: int
    metrics_saved: int
    processes_saved: int


class SnapshotPersistenceService:
    def __init__(self, database: Database):
        self.database = database

        self.snapshot_repository = SnapshotRepository(database)
        self.metric_repository = MetricRepository(database)
        self.process_repository = ProcessRepository(database)

    def save_snapshot(
        self,
        snapshot: SystemSnapshot,
    ) -> SnapshotPersistenceResult:

        with self.database.connect() as connection:

            snapshot_id = self.snapshot_repository.save_snapshot(
                snapshot.timestamp,
                connection=connection,
            )

            metrics_saved = self.metric_repository.save_metrics(
                snapshot_id,
                snapshot.metrics,
                connection=connection,
            )

            processes_saved = self.process_repository.save_processes(
                snapshot_id,
                snapshot.processes,
                connection=connection,
            )

        return SnapshotPersistenceResult(
            snapshot_id=snapshot_id,
            metrics_saved=metrics_saved,
            processes_saved=processes_saved,
        )
