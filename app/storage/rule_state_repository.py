
from datetime import datetime

from app.models.rule_state import RuleState
from app.storage.database import Database


class RuleStateRepository:
    def __init__(self, database: Database):
        self.database = database

    def get_state(
        self,
        rule_id: str,
        connection=None,
    ) -> RuleState | None:
        query = """
                SELECT rule_id, pending_since, last_evaluated_at,
                       consecutive_count
                FROM rule_states
                WHERE rule_id = ?
        """

        if connection is not None:
            row = connection.execute(query, (rule_id,)).fetchone()
        else:
            with self.database.connect() as connection:
                row = connection.execute(query, (rule_id,)).fetchone()

        if row is None:
            return None

        return self._row_to_state(row)

    def save_state(
        self,
        state: RuleState,
        connection=None,
    ) -> RuleState:
        query = """
            INSERT INTO rule_states (
                rule_id,
                pending_since,
                last_evaluated_at,
                consecutive_count
            )
            VALUES (?, ?, ?, ?)
            ON CONFLICT(rule_id) DO UPDATE SET
                pending_since = excluded.pending_since,
                last_evaluated_at = excluded.last_evaluated_at,
                consecutive_count = excluded.consecutive_count
        """

        parameters = (
            state.rule_id,
            state.pending_since.isoformat()
            if state.pending_since else None,
            state.last_evaluated_at.isoformat()
            if state.last_evaluated_at else None,
            state.consecutive_count,
        )

        if connection is not None:
            connection.execute(query, parameters)
            return state

        with self.database.connect() as connection:
            connection.execute(query, parameters)

        return state

    def reset_pending_state(
        self,
        rule_id: str,
        evaluated_at: datetime,
        connection=None,
    ) -> RuleState:
        state = RuleState(
            rule_id=rule_id,
            pending_since=None,
            last_evaluated_at=evaluated_at,
            consecutive_count=0,
        )

        return self.save_state(state, connection=connection)

    @staticmethod
    def _row_to_state(row) -> RuleState:
        return RuleState(
            rule_id=row["rule_id"],
            pending_since=(
                datetime.fromisoformat(row["pending_since"])
                if row["pending_since"] else None
            ),
            last_evaluated_at=(
                datetime.fromisoformat(row["last_evaluated_at"])
                if row["last_evaluated_at"] else None
            ),
            consecutive_count=row["consecutive_count"],
        )
