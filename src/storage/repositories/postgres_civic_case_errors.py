"""Provider-local exception contracts for PostgreSQL CivicCase persistence."""
from src.storage.repositories.civic_case import CivicCaseConcurrencyError


class PostgresCivicCasePersistenceError(RuntimeError):
    """Raised when PostgreSQL Civic Case persistence fails."""

class PostgresCivicCaseConcurrencyError(CivicCaseConcurrencyError):
    """Raised when optimistic concurrency detects a stale case version."""
