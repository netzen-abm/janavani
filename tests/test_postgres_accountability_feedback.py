from __future__ import annotations

import os
import secrets
from pathlib import Path

import pytest

DSN = os.getenv("JANAVANI_POSTGRES_TEST_DSN")
MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "db/migrations/20261230120000_accountability_feedback.sql"
)


@pytest.mark.skipif(not DSN, reason="requires JANAVANI_POSTGRES_TEST_DSN")
def test_postgres_feedback_round_trip_and_restricted_role():
    psycopg = pytest.importorskip("psycopg")
    from psycopg import sql
    from psycopg.conninfo import make_conninfo

    from src.capabilities.accountability_feedback import AccountabilityFeedbackCapability
    from src.storage.repositories.postgres_accountability_feedback import (
        FEEDBACK_SERVICE_ROLE,
        PostgresAccountabilityFeedbackRepository,
    )

    password = secrets.token_urlsafe(24)
    feedback_ids: list[str] = []
    role_created = False
    admin = psycopg.connect(DSN, autocommit=True)

    try:
        with admin.cursor() as cursor:
            cursor.execute(
                "SELECT 1 FROM pg_roles WHERE rolname = %s",
                (FEEDBACK_SERVICE_ROLE,),
            )
            if cursor.fetchone() is not None:
                raise RuntimeError(
                    "Disposable PostgreSQL test database must not pre-create "
                    "janavani_feedback_service"
                )
            cursor.execute(
                sql.SQL(
                    "CREATE ROLE {} LOGIN PASSWORD {} NOSUPERUSER NOCREATEDB "
                    "NOCREATEROLE NOINHERIT NOBYPASSRLS"
                ).format(sql.Identifier(FEEDBACK_SERVICE_ROLE), sql.Literal(password))
            )
            role_created = True
            cursor.execute(MIGRATION.read_text(encoding="utf-8"))

        feedback_dsn = make_conninfo(
            DSN, user=FEEDBACK_SERVICE_ROLE, password=password
        )
        with pytest.raises(RuntimeError, match="janavani_feedback_service"):
            PostgresAccountabilityFeedbackRepository(dsn=DSN)

        repository = PostgresAccountabilityFeedbackRepository(dsn=feedback_dsn)
        capability = AccountabilityFeedbackCapability(repository)
        private_narrative = "Private citizen narrative with contact@example.test and CASE-PII-123"
        first = capability.record(
            office_id="TEST-ULB-01",
            rating=5,
            issue=private_narrative,
            department_name="Free-form department label",
            actor_ref="private-principal-not-persisted",
            source_channel="web",
        )
        feedback_ids.append(first.feedback_id)
        second = capability.record(
            office_id="TEST-ULB-01",
            rating=3,
            issue="The acknowledgement took longer than expected.",
            source_channel="telegram",
        )
        feedback_ids.append(second.feedback_id)

        loaded = repository.get(first.feedback_id)
        assert loaded is not None
        assert loaded.office_id == "TEST-ULB-01"
        assert loaded.rating == 5
        assert loaded.issue == ""
        assert loaded.department_name is None
        assert loaded.actor_ref is None
        assert len(repository.list_for_office("TEST-ULB-01")) == 2

        with admin.cursor() as cursor:
            cursor.execute(
                """
                SELECT column_name FROM information_schema.columns
                WHERE table_schema = 'public' AND table_name = 'accountability_feedback'
                """
            )
            persisted_columns = {row[0] for row in cursor.fetchall()}
            assert not {"issue", "department_name", "actor_ref"} & persisted_columns
            cursor.execute(
                "SELECT to_jsonb(f)::text FROM public.accountability_feedback f "
                "WHERE feedback_id = %s",
                (first.feedback_id,),
            )
            persisted_row = cursor.fetchone()[0]
            assert private_narrative not in persisted_row
            assert "contact@example.test" not in persisted_row

        with psycopg.connect(feedback_dsn) as service:
            with pytest.raises(psycopg.errors.InsufficientPrivilege):
                with service.transaction():
                    service.execute(
                        "UPDATE public.accountability_feedback SET rating = 1 WHERE feedback_id = %s",
                        (first.feedback_id,),
                    )
            with pytest.raises(psycopg.errors.InsufficientPrivilege):
                with service.transaction():
                    service.execute(
                        "DELETE FROM public.accountability_feedback WHERE feedback_id = %s",
                        (first.feedback_id,),
                    )
    finally:
        try:
            if feedback_ids:
                with admin.cursor() as cursor:
                    cursor.execute(
                        "DELETE FROM public.accountability_feedback WHERE feedback_id = ANY(%s)",
                        (feedback_ids,),
                    )
            if role_created:
                with admin.cursor() as cursor:
                    cursor.execute(
                        sql.SQL("DROP OWNED BY {}").format(sql.Identifier(FEEDBACK_SERVICE_ROLE))
                    )
                    cursor.execute(
                        sql.SQL("DROP ROLE {}").format(sql.Identifier(FEEDBACK_SERVICE_ROLE))
                    )
        finally:
            admin.close()
