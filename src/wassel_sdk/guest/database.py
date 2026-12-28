"""Ergonomic access to the imported ``wassel:database/sql@0.1.0`` interface."""

from __future__ import annotations

from collections.abc import Sequence

from wassel_sdk_guest_wit.imports import sql as _sql

from componentize_py_types import Err


class DatabaseError(RuntimeError):
    """Raised when a database query returns a WIT error."""


def query(
    statement: str,
    params: Sequence[str] = (),
) -> list[list[str | None]]:
    """Execute a PostgreSQL query with optional positional text parameters.

    Returns rows in query order.  Each column value is text or ``None`` for
    SQL NULL.  Raises :class:`DatabaseError` when the database reports an error.
    """
    if isinstance(params, (str, bytes)):
        raise TypeError("params must be a sequence of parameter strings")
    try:
        rows = _sql.query(statement, list(params))
    except Err as error:
        message = error.value if isinstance(error.value, str) else str(error.value)
        raise DatabaseError(message) from None
    return [list(row) for row in rows]
