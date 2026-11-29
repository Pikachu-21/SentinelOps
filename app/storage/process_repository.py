
from app.models.process import ProcessInfo
from app.storage.database import Database


class ProcessRepository:
    def __init__(self, database: Database):
        self.database = database

    def save_processes(
        self,
        snapshot_id: int,
        processes: list[ProcessInfo],
        connection=None,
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

        if connection is not None:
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

    
    def get_processes(
        self,
        snapshot_id: int,
        process_name: str | None = None,
        limit: int = 100,
    ) -> list[ProcessInfo]:
        if limit <= 0:
            raise ValueError("Limit must be greater than zero")

        query = """
            SELECT pid, name, cpu_percent, memory_mb
            FROM processes
            WHERE snapshot_id = ?
        """

        parameters = [snapshot_id]

        if process_name is not None:
            query += " AND name = ?"
            parameters.append(process_name)

        query += " ORDER BY cpu_percent DESC, pid ASC"
        query += " LIMIT ?"
        parameters.append(limit)

        with self.database.connect() as connection:
            rows = connection.execute(
                query,
                parameters,
            ).fetchall()

        return [
            ProcessInfo(
                pid=row["pid"],
                name=row["name"],
                cpu_percent=row["cpu_percent"],
                memory_mb=row["memory_mb"],
            )
            for row in rows
        ]

