
import sqlite3

from app.storage.database import Database


def test_database_initialization_creates_file(tmp_path):
    database_path = tmp_path / "data" / "sentinelops.db"
    database = Database(database_path)

    database.initialize()

    assert database_path.exists()


def test_connection_returns_named_rows(tmp_path):
    database = Database(tmp_path / "sentinelops.db")

    with database.connect() as connection:
        row = connection.execute("SELECT 1 AS value").fetchone()

        assert row["value"] == 1


def test_connection_commits_successful_transaction(tmp_path):
    database = Database(tmp_path / "sentinelops.db")

    with database.connect() as connection:
        connection.execute(
            "CREATE TABLE test_table (value INTEGER)"
        )
        connection.execute(
            "INSERT INTO test_table VALUES (42)"
        )

    with database.connect() as connection:
        row = connection.execute(
            "SELECT value FROM test_table"
        ).fetchone()

        assert row["value"] == 42


def test_connection_rolls_back_failed_transaction(tmp_path):
    database = Database(tmp_path / "sentinelops.db")

    with database.connect() as connection:
        connection.execute(
            "CREATE TABLE test_table (value INTEGER)"
        )

    try:
        with database.connect() as connection:
            connection.execute(
                "INSERT INTO test_table VALUES (99)"
            )
            raise RuntimeError("Simulated failure")
    except RuntimeError:
        pass

    with database.connect() as connection:
        row = connection.execute(
            "SELECT COUNT(*) AS count FROM test_table"
        ).fetchone()

        assert row["count"] == 0


def test_initialize_creates_all_tables(tmp_path):
    database = Database(tmp_path / "sentinelops.db")
    database.initialize()

    with database.connect() as connection:
        tables = {
            row["name"]
            for row in connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                """
            ).fetchall()
        }

    assert {"snapshots", "metrics", "processes"}.issubset(tables)


def test_initialize_creates_indexes(tmp_path):
    database = Database(tmp_path / "sentinelops.db")
    database.initialize()

    with database.connect() as connection:
        indexes = {
            row["name"]
            for row in connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'index'
                """
            ).fetchall()
        }

    expected_indexes = {
        "idx_snapshots_timestamp",
        "idx_metrics_name_timestamp",
        "idx_metrics_snapshot_id",
        "idx_processes_name",
    }

    assert expected_indexes.issubset(indexes)


def test_schema_enforces_foreign_keys(tmp_path):
    database = Database(tmp_path / "sentinelops.db")
    database.initialize()

    with database.connect() as connection:
        try:
            connection.execute(
                """
                INSERT INTO metrics (
                    snapshot_id,
                    name,
                    value,
                    unit,
                    timestamp,
                    source
                )
                VALUES (999, 'cpu_usage', 50, 'percent',
                        '2026-11-29T00:00:00+00:00', 'cpu')
                """
            )
        except sqlite3.IntegrityError:
            pass
        else:
            raise AssertionError(
                "Foreign-key constraint was not enforced."
            )


def test_snapshot_deletion_cascades_to_children(tmp_path):
    database = Database(tmp_path / "sentinelops.db")
    database.initialize()

    with database.connect() as connection:
        cursor = connection.execute(
            """
            INSERT INTO snapshots (timestamp)
            VALUES ('2026-11-29T00:00:00+00:00')
            """
        )
        snapshot_id = cursor.lastrowid

        connection.execute(
            """
            INSERT INTO metrics (
                snapshot_id,
                name,
                value,
                unit,
                timestamp,
                source
            )
            VALUES (?, 'cpu_usage', 50, 'percent',
                    '2026-11-29T00:00:00+00:00', 'cpu')
            """,
            (snapshot_id,),
        )

        connection.execute(
            """
            INSERT INTO processes (
                snapshot_id,
                pid,
                name,
                cpu_percent,
                memory_mb
            )
            VALUES (?, 100, 'python', 1.5, 25.0)
            """,
            (snapshot_id,),
        )

    with database.connect() as connection:
        connection.execute(
            "DELETE FROM snapshots WHERE snapshot_id = ?",
            (snapshot_id,),
        )

    with database.connect() as connection:
        metric_count = connection.execute(
            "SELECT COUNT(*) FROM metrics WHERE snapshot_id = ?",
            (snapshot_id,),
        ).fetchone()[0]

        process_count = connection.execute(
            "SELECT COUNT(*) FROM processes WHERE snapshot_id = ?",
            (snapshot_id,),
        ).fetchone()[0]

    assert metric_count == 0
    assert process_count == 0
