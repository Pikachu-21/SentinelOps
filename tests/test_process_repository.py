
import sqlite3

import pytest

from app.models.process import ProcessInfo
from app.storage.database import Database
from app.storage.process_repository import ProcessRepository


@pytest.fixture
def repository(tmp_path):
    database = Database(tmp_path / "test.db")
    database.initialize()

    with database.connect() as connection:
        cursor = connection.execute(
            """
            INSERT INTO snapshots (timestamp)
            VALUES (?)
            """,
            ("2026-11-29T00:00:00+00:00",),
        )
        snapshot_id = cursor.lastrowid

    return ProcessRepository(database), database, snapshot_id


def make_process(
    pid=1234,
    name="test-process",
    cpu_percent=12.5,
    memory_mb=64.0,
):
    return ProcessInfo(
        pid=pid,
        name=name,
        cpu_percent=cpu_percent,
        memory_mb=memory_mb,
    )


def test_save_multiple_processes(repository):
    repo, database, snapshot_id = repository

    processes = [
        make_process(1001, "process-a", 10.0, 50.0),
        make_process(1002, "process-b", 20.0, 75.0),
    ]

    inserted = repo.save_processes(snapshot_id, processes)

    assert inserted == 2

    with database.connect() as connection:
        rows = connection.execute(
            """
            SELECT * FROM processes
            WHERE snapshot_id = ?
            """,
            (snapshot_id,),
        ).fetchall()

    assert len(rows) == 2


def test_save_empty_process_list(repository):
    repo, database, snapshot_id = repository

    inserted = repo.save_processes(snapshot_id, [])

    assert inserted == 0

    with database.connect() as connection:
        rows = connection.execute(
            """
            SELECT * FROM processes
            WHERE snapshot_id = ?
            """,
            (snapshot_id,),
        ).fetchall()

    assert len(rows) == 0


def test_process_fields_are_preserved(repository):
    repo, database, snapshot_id = repository

    process = make_process(
        pid=4321,
        name="python",
        cpu_percent=35.5,
        memory_mb=128.75,
    )

    repo.save_processes(snapshot_id, [process])

    with database.connect() as connection:
        row = connection.execute(
            """
            SELECT pid, name, cpu_percent, memory_mb
            FROM processes
            WHERE snapshot_id = ?
            """,
            (snapshot_id,),
        ).fetchone()

    assert row["pid"] == 4321
    assert row["name"] == "python"
    assert row["cpu_percent"] == pytest.approx(35.5)
    assert row["memory_mb"] == pytest.approx(128.75)


def test_duplicate_process_rolls_back_batch(repository):
    repo, database, snapshot_id = repository

    processes = [
        make_process(1001, "valid-process"),
        make_process(1001, "duplicate-process"),
    ]

    with pytest.raises(sqlite3.IntegrityError):
        repo.save_processes(snapshot_id, processes)

    with database.connect() as connection:
        rows = connection.execute(
            """
            SELECT * FROM processes
            WHERE snapshot_id = ?
            """,
            (snapshot_id,),
        ).fetchall()

    assert len(rows) == 0
