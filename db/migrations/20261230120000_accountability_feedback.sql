-- Aggregate-only accountability feedback persistence.
-- Provision janavani_feedback_service as LOGIN / NOSUPERUSER / NOBYPASSRLS first.
-- Citizen narratives, actor references and free-form department labels are not stored.
BEGIN;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_roles
        WHERE rolname = 'janavani_feedback_service'
          AND rolcanlogin AND NOT rolsuper AND NOT rolbypassrls
    ) THEN
        RAISE EXCEPTION
            'Provision janavani_feedback_service as LOGIN, NOSUPERUSER and NOBYPASSRLS before this migration';
    END IF;
END
$$;

CREATE TABLE IF NOT EXISTS public.accountability_feedback (
    feedback_id text PRIMARY KEY,
    office_id text NOT NULL CHECK (
        office_id ~ '^[A-Za-z0-9][A-Za-z0-9._:/-]{0,79}$'
    ),
    rating smallint NOT NULL CHECK (rating BETWEEN 1 AND 5),
    submitted_at timestamptz NOT NULL,
    source_channel text CHECK (
        source_channel IS NULL OR source_channel ~ '^[a-z0-9_-]{1,32}$'
    )
);

CREATE INDEX IF NOT EXISTS accountability_feedback_office_time_idx
    ON public.accountability_feedback (office_id, submitted_at DESC, feedback_id);

ALTER TABLE public.accountability_feedback ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.accountability_feedback FORCE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS accountability_feedback_service_only
    ON public.accountability_feedback;
CREATE POLICY accountability_feedback_service_only
ON public.accountability_feedback
FOR ALL
USING (current_user = 'janavani_feedback_service')
WITH CHECK (current_user = 'janavani_feedback_service');

REVOKE ALL ON TABLE public.accountability_feedback FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO janavani_feedback_service;
GRANT SELECT, INSERT ON TABLE public.accountability_feedback TO janavani_feedback_service;
REVOKE UPDATE, DELETE, TRUNCATE ON TABLE public.accountability_feedback
    FROM janavani_feedback_service;

COMMIT;
