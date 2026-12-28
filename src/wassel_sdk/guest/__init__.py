"""Idiomatic Python guest SDK for the ``wassel:guest@0.1.0`` world.

The world exports ``wassel:guest/application`` to the WasseL transport and
imports ``wassel:database/sql@0.1.0``.  A plugin only needs to subclass
:class:`GuestApplication` as ``Application`` and implement
:meth:`GuestApplication.handle_request`; use :func:`database.query` to run
parameterized SQL in the imported database.
"""

from .application import GuestApplication, Request, Response
from .database import DatabaseError, query

__all__ = [
    "DatabaseError",
    "GuestApplication",
    "Request",
    "Response",
    "query",
]
