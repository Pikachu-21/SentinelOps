
from app.core.engine import MonitoringEngine
from app.storage.database import Database
from app.storage.process_repository import ProcessRepository


def main():
    # Initialize the database and schema
    database = Database()
    database.initialize()

    # Collect a live system snapshot
    engine = MonitoringEngine()
    snapshot = engine.collect_snapshot()

    # Create a snapshot record
    with database.connect() as connection:
        cursor = connection.execute(
            """
            INSERT INTO snapshots (timestamp)
            VALUES (?)
            """,
            (snapshot.timestamp.isoformat(),),
        )
        snapshot_id = cursor.lastrowid

    # Persist collected processes
    repository = ProcessRepository(database)

    inserted = repository.save_processes(
        snapshot_id,
        snapshot.processes,
    )

    # Retrieve and inspect stored processes
    with database.connect() as connection:
        rows = connection.execute(
            """
            SELECT pid, name, cpu_percent, memory_mb
            FROM processes
            WHERE snapshot_id = ?
            ORDER BY cpu_percent DESC
            """,
            (snapshot_id,),
        ).fetchall()

    print("\nSentinelOps - Process Storage Verification")
    print("=" * 55)
    print(f"Snapshot ID: {snapshot_id}")
    print(f"Processes collected: {len(snapshot.processes)}")
    print(f"Processes inserted: {inserted}")
    print("\nStored processes:")
    print("-" * 55)

    for row in rows:
        print(
            f"PID: {row['pid']} | "
            f"Name: {row['name']} | "
            f"CPU: {row['cpu_percent']:.2f}% | "
            f"Memory: {row['memory_mb']:.2f} MB"
        )

    print("\nProcess storage verification completed!")


if __name__ == "__main__":
    main()
