
from app.models.process import ProcessInfo
from app.storage.database import Database


class ProcessRepository:
    def __init__(self, database: Database):
        self.database = database

    def save_processes(
        self,
        snapshot_id: int,
        processes: list[ProcessInfo],
    ) -> int:
        if not processes:
            return 0

        records = [
            (
                snapshot_id,
                process.pid,
                process.name,
                process.cpu_percent,
                process.memory_mb,
            )
            for process in processes
        ]

        with self.database.connect() as connection:
            connection.executemany(
                """
                INSERT INTO processes (
                    snapshot_id,
                    pid,
                    name,
                    cpu_percent,
                    memory_mb
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                records,
            )

        return len(records)
