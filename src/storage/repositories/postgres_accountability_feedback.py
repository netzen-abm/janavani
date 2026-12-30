"""Dedicated PostgreSQL persistence for canonical accountability feedback."""
from __future__ import annotations

import os
from typing import Any, Callable

from src.core.accountability_feedback import AccountabilityFeedback

FEEDBACK_SERVICE_ROLE = "janavani_feedback_service"
_FIELDS = (
    "feedback_id, office_id, rating, issue, submitted_at, department_name, source_channel"
)


class PostgresAccountabilityFeedbackRepository:
    """Persist feedback through a restricted, RLS-protected database role."""

    def __init__(
        self, *, connection_factory: Callable[[], Any] | None = None, dsn: str | None = None
    ) -> None:
        if connection_factory is None and not (dsn or os.getenv("JANAVANI_ACCOUNTABILITY_FEEDBACK_DSN")):
            raise ValueError("PostgreSQL feedback provider requires a dedicated DSN")
        self._connection_factory = connection_factory
        self._dsn = dsn or os.getenv("JANAVANI_ACCOUNTABILITY_FEEDBACK_DSN")
        self._validate_connection()

    def _connect(self):
        if self._connection_factory is not None:
            return self._connection_factory()
        try:
            import psycopg
        except ImportError as exc:
            raise RuntimeError("Psycopg 3 is required for PostgreSQL feedback persistence") from exc
        return psycopg.connect(self._dsn)

    def _validate_connection(self) -> None:
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT current_user, rolcanlogin, rolsuper, rolbypassrls "
                    "FROM pg_roles WHERE rolname = current_user"
                )
                role = cursor.fetchone()
                if (
                    role is None or role[0] != FEEDBACK_SERVICE_ROLE
                    or not role[1] or role[2] or role[3]
                ):
                    raise RuntimeError(
                        "Feedback database connection must use the LOGIN, NO-SUPERUSER, "
                        "NO-BYPASSRLS janavani_feedback_service role"
                    )
                cursor.execute(
                    """
                    SELECT c.relrowsecurity, c.relforcerowsecurity,
                           has_schema_privilege(current_user, 'public', 'USAGE'),
                           has_table_privilege(current_user, 'public.accountability_feedback', 'SELECT'),
                           has_table_privilege(current_user, 'public.accountability_feedback', 'INSERT'),
                           has_table_privilege(current_user, 'public.accountability_feedback', 'UPDATE'),
                           has_table_privilege(current_user, 'public.accountability_feedback', 'DELETE'),
                           has_table_privilege(current_user, 'public.accountability_feedback', 'TRUNCATE')
                    FROM pg_class c
                    WHERE c.oid = to_regclass('public.accountability_feedback')
                    """
                )
                privileges = cursor.fetchone()
                if privileges is None:
                    raise RuntimeError(
                        "accountability_feedback schema is missing; apply its migration first"
                    )
                (
                    rls_enabled, rls_forced, schema_usage, can_select, can_insert,
                    can_update, can_delete, can_truncate,
                ) = privileges
                if not rls_enabled or not rls_forced:
                    raise RuntimeError(
                        "Accountability feedback requires ENABLE and FORCE ROW LEVEL SECURITY"
                    )
                if (
                    not schema_usage or not can_select or not can_insert
                    or can_update or can_delete or can_truncate
                ):
                    raise RuntimeError(
                        "Feedback service role must have schema USAGE and SELECT/INSERT only"
                    )

    def save(self, feedback: AccountabilityFeedback) -> AccountabilityFeedback:
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    f"INSERT INTO public.accountability_feedback ({_FIELDS}) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (
                        feedback.feedback_id, feedback.office_id, feedback.rating,
                        feedback.issue, feedback.submitted_at, feedback.department_name,
                        feedback.source_channel,
                    ),
                )
        return feedback

    def get(self, feedback_id: str) -> AccountabilityFeedback | None:
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    f"SELECT {_FIELDS} FROM public.accountability_feedback WHERE feedback_id = %s",
                    (feedback_id,),
                )
                row = cursor.fetchone()
        return self._hydrate(row) if row else None

    def list_for_office(self, office_id: str) -> list[AccountabilityFeedback]:
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    f"SELECT {_FIELDS} FROM public.accountability_feedback "
                    "WHERE office_id = %s ORDER BY submitted_at, feedback_id",
                    (office_id,),
                )
                rows = cursor.fetchall()
        return [self._hydrate(row) for row in rows]

    @staticmethod
    def _hydrate(row) -> AccountabilityFeedback:
        submitted_at = row[4].isoformat() if hasattr(row[4], "isoformat") else str(row[4])
        # Actor references are deliberately not persisted in this feedback table.
        return AccountabilityFeedback(
            feedback_id=row[0], office_id=row[1], rating=row[2], issue=row[3],
            submitted_at=submitted_at, department_name=row[5], actor_ref=None,
            source_channel=row[6],
        )
