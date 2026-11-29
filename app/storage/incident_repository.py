from datetime import datetime

from app.models.incident import Incident


class IncidentRepository:
    """Persistence operations for monitoring incidents."""

    def __init__(self, database):
        self.database = database

    @staticmethod
    def _row_to_incident(row) -> Incident:
        return Incident(
            incident_id=row["incident_id"],
            rule_id=row["rule_id"],
            title=row["title"],
            description=row["description"],
            severity=row["severity"],
            status=row["status"],
            triggered_value=row["triggered_value"],
            latest_value=row["latest_value"],
            threshold_value=row["threshold_value"],
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
            resolved_at=(
                datetime.fromisoformat(row["resolved_at"])
                if row["resolved_at"] is not None
                else None
            ),
        )

    @staticmethod
    def _serialize_timestamp(timestamp: datetime) -> str:
        if timestamp.tzinfo is None or timestamp.utcoffset() is None:
            raise ValueError("Timestamp must be timezone-aware")

        return timestamp.isoformat()

    def create_incident(
        self,
        incident: Incident,
        connection=None,
    ) -> int:
        if incident.incident_id is not None:
            raise ValueError(
                "New incidents must not have an assigned incident ID"
            )

        if incident.status != "active":
            raise ValueError(
                "New incidents must have active status"
            )

        query = """
            INSERT INTO incidents (
                rule_id,
                title,
                description,
                severity,
                status,
                triggered_value,
                latest_value,
                threshold_value,
                created_at,
                updated_at,
                resolved_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        parameters = (
            incident.rule_id,
            incident.title,
            incident.description,
            incident.severity,
            incident.status,
            incident.triggered_value,
            incident.latest_value,
            incident.threshold_value,
            self._serialize_timestamp(incident.created_at),
            self._serialize_timestamp(incident.updated_at),
            (
                self._serialize_timestamp(incident.resolved_at)
                if incident.resolved_at is not None
                else None
            ),
        )

        if connection is not None:
            cursor = connection.execute(query, parameters)
            return cursor.lastrowid

        with self.database.connect() as connection:
            cursor = connection.execute(query, parameters)
            return cursor.lastrowid

    def get_incident(
        self,
        incident_id: int,
    ) -> Incident | None:
        query = """
            SELECT *
            FROM incidents
            WHERE incident_id = ?
        """

        with self.database.connect() as connection:
            row = connection.execute(
                query,
                (incident_id,),
            ).fetchone()

        if row is None:
            return None

        return self._row_to_incident(row)

    def get_active_incident_for_rule(
        self,
        rule_id: str,
        connection=None,
    ) -> Incident | None:
        query = """
            SELECT *
            FROM incidents
            WHERE rule_id = ?
              AND status = 'active'
        """

        if connection is not None:
            row = connection.execute(
                query,
                (rule_id,),
            ).fetchone()
        else:
            with self.database.connect() as connection:
                row = connection.execute(
                    query,
                    (rule_id,),
                ).fetchone()

        if row is None:
            return None

        return self._row_to_incident(row)

    def get_incidents(
        self,
        rule_id: str | None = None,
        status: str | None = None,
        severity: str | None = None,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
        limit: int = 100,
    ) -> list[Incident]:
        if limit <= 0:
            raise ValueError("Limit must be positive")

        if start_time is not None and end_time is not None:
            if start_time > end_time:
                raise ValueError(
                    "Start time cannot be later than end time"
                )

        query = "SELECT * FROM incidents"
        conditions = []
        parameters = []

        if rule_id is not None:
            conditions.append("rule_id = ?")
            parameters.append(rule_id)

        if status is not None:
            conditions.append("status = ?")
            parameters.append(status)

        if severity is not None:
            conditions.append("severity = ?")
            parameters.append(severity)

        if start_time is not None:
            conditions.append("created_at >= ?")
            parameters.append(
                self._serialize_timestamp(start_time)
            )

        if end_time is not None:
            conditions.append("created_at <= ?")
            parameters.append(
                self._serialize_timestamp(end_time)
            )

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += """
            ORDER BY created_at DESC, incident_id DESC
            LIMIT ?
        """

        parameters.append(limit)

        with self.database.connect() as connection:
            rows = connection.execute(
                query,
                parameters,
            ).fetchall()

        return [
            self._row_to_incident(row)
            for row in rows
        ]

    def update_incident(
        self,
        incident: Incident,
        connection=None,
    ) -> bool:
        if incident.incident_id is None:
            raise ValueError(
                "Incident ID is required for updating"
            )

        if incident.status != "active":
            raise ValueError(
                "Only active incidents can be updated"
            )

        query = """
            UPDATE incidents
            SET title = ?,
                description = ?,
                severity = ?,
                latest_value = ?,
                updated_at = ?
            WHERE incident_id = ?
              AND status = 'active'
        """

        parameters = (
            incident.title,
            incident.description,
            incident.severity,
            incident.latest_value,
            self._serialize_timestamp(incident.updated_at),
            incident.incident_id,
        )

        if connection is not None:
            cursor = connection.execute(
                query,
                parameters,
            )
            return cursor.rowcount > 0

        with self.database.connect() as connection:
            cursor = connection.execute(
                query,
                parameters,
            )
            return cursor.rowcount > 0

    def resolve_incident(
        self,
        incident_id: int,
        resolved_at: datetime,
        connection=None,
    ) -> bool:
        resolved_at_str = self._serialize_timestamp(resolved_at)

        def perform_resolution(conn):
            row = conn.execute(
                """
                SELECT created_at
                FROM incidents
                WHERE incident_id = ?
                """,
                (incident_id,),
            ).fetchone()

            if row is None:
                return False

            created_at = datetime.fromisoformat(row["created_at"])

            if resolved_at < created_at:
                raise ValueError(
                    "Resolution timestamp cannot precede creation"
                )

            cursor = conn.execute(
               """
               UPDATE incidents
               SET status = 'resolved',
                    updated_at = ?,
                    resolved_at = ?
                WHERE incident_id = ?
                  AND status = 'active'
                """,
                (
                    resolved_at_str,
                    resolved_at_str,
                    incident_id,
                ),
            )

            return cursor.rowcount > 0

        if connection is not None:
            return perform_resolution(connection)

        with self.database.connect() as connection:
            return perform_resolution(connection)