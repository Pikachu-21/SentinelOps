
from datetime import datetime, timezone

from app.models.monitoring_rule import MonitoringRule
from app.storage.database import Database


class RuleRepository:
    def __init__(self, database: Database):
        self.database = database

    def create_rule(
        self,
        rule: MonitoringRule,
        connection=None,
    ) -> MonitoringRule:
        created_at = datetime.now(timezone.utc).isoformat()

        parameters = (
            rule.rule_id,
            rule.name,
            rule.metric_name,
            rule.operator,
            rule.threshold,
            rule.severity,
            rule.duration_seconds,
            int(rule.enabled),
            created_at,
        )

        query = """
            INSERT INTO monitoring_rules (
                rule_id,
                name,
                metric_name,
                operator,
                threshold,
                severity,
                duration_seconds,
                enabled,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        if connection is not None:
            connection.execute(query, parameters)
            return rule

        with self.database.connect() as connection:
            connection.execute(query, parameters)

        return rule

    def get_rule(
        self,
        rule_id: str,
    ) -> MonitoringRule | None:
        query = """
            SELECT *
            FROM monitoring_rules
            WHERE rule_id = ?
        """

        with self.database.connect() as connection:
            row = connection.execute(
                query,
                (rule_id,),
            ).fetchone()

        if row is None:
            return None

        return self._row_to_rule(row)

    def get_rules(
        self,
        enabled_only: bool = False,
        connection=None,
    ) -> list[MonitoringRule]:
        query = "SELECT * FROM monitoring_rules"

        if enabled_only:
            query += " WHERE enabled = 1"

        query += " ORDER BY created_at ASC, rule_id ASC"

        if connection is not None:
           rows = connection.execute(query).fetchall()
        else:
            with self.database.connect() as connection:
                rows = connection.execute(query).fetchall()

        return [self._row_to_rule(row) for row in rows]

    def update_rule(
        self,
        rule: MonitoringRule,
        connection=None,
    ) -> bool:
        query = """
            UPDATE monitoring_rules
            SET
                name = ?,
                metric_name = ?,
                operator = ?,
                threshold = ?,
                severity = ?,
                duration_seconds = ?,
                enabled = ?
            WHERE rule_id = ?
        """

        parameters = (
            rule.name,
            rule.metric_name,
            rule.operator,
            rule.threshold,
            rule.severity,
            rule.duration_seconds,
            int(rule.enabled),
            rule.rule_id,
        )

        if connection is not None:
            cursor = connection.execute(query, parameters)
            return cursor.rowcount > 0

        with self.database.connect() as connection:
            cursor = connection.execute(query, parameters)
            return cursor.rowcount > 0

    def set_rule_enabled(
        self,
        rule_id: str,
        enabled: bool,
        connection=None,
    ) -> bool:
        if not isinstance(enabled, bool):
            raise ValueError("Enabled must be a boolean")

        query = """
            UPDATE monitoring_rules
            SET enabled = ?
            WHERE rule_id = ?
        """

        parameters = (int(enabled), rule_id)

        if connection is not None:
            cursor = connection.execute(query, parameters)
            return cursor.rowcount > 0

        with self.database.connect() as connection:
            cursor = connection.execute(query, parameters)
            return cursor.rowcount > 0

    @staticmethod
    def _row_to_rule(row) -> MonitoringRule:
        return MonitoringRule(
            rule_id=row["rule_id"],
            name=row["name"],
            metric_name=row["metric_name"],
            operator=row["operator"],
            threshold=row["threshold"],
            severity=row["severity"],
            duration_seconds=row["duration_seconds"],
            enabled=bool(row["enabled"]),
        )
