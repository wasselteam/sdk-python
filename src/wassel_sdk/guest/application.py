"""Pythonic interface for the exported ``wassel:guest/application`` world."""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from wassel_sdk_guest_wit.exports import Application as _ExportedApplication
from wassel_sdk_guest_wit.exports.application import Response as _WitResponse


@dataclass(frozen=True, slots=True)
class Request:
    """An incoming HTTP request.

    The WIT guest world passes the request target as a single string.  Query
    parameters are split out into :attr:`query` while :attr:`path` contains the
    path component only.
    """

    method: str
    path: str
    body: str = ""
    query: str = ""

    @classmethod
    def from_wit(cls, method: str, path: str, body: str) -> Request:
        """Create a request from the three WIT arguments."""
        path_only, separator, query = path.partition("?")
        return cls(
            method=method,
            path=path_only,
            body=body,
            query=query if separator else "",
        )


@dataclass(frozen=True, slots=True)
class Response:
    """An HTTP response returned by a guest application."""

    status: int = 200
    content_type: str = "text/plain; charset=utf-8"
    body: str = ""

    def __post_init__(self) -> None:
        if not 100 <= self.status <= 599:
            raise ValueError(f"invalid HTTP status code: {self.status}")

    @classmethod
    def text(cls, body: str = "", *, status: int = 200) -> Response:
        """Create a UTF-8 plain-text response."""
        return cls(status=status, body=body)

    @classmethod
    def html(cls, body: str, *, status: int = 200) -> Response:
        """Create a UTF-8 HTML response."""
        return cls(
            status=status,
            content_type="text/html; charset=utf-8",
            body=body,
        )

    @classmethod
    def json(cls, data: Any, *, status: int = 200) -> Response:
        """Create a compact UTF-8 JSON response."""
        body = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        return cls(
            status=status,
            content_type="application/json; charset=utf-8",
            body=body,
        )

    def to_wit(self) -> _WitResponse:
        """Convert to the generated WIT response value."""
        return _WitResponse(
            status=self.status,
            content_type=self.content_type,
            body=self.body,
        )


class GuestApplication(_ExportedApplication, ABC):
    """Base class for the exported ``wassel:guest/application`` interface.

    Subclass it as ``Application`` in the module passed to
    ``componentize-py componentize``::

        from wassel_sdk.guest import GuestApplication, Request, Response

        class Application(GuestApplication):
            def handle_request(self, request: Request) -> Response:
                return Response.json({"hello": "world"})
    """

    def handle(self, method: str, path: str, body: str) -> _WitResponse:
        """WIT entry point; uncaught exceptions become HTTP 500 responses."""
        request = Request.from_wit(method, path, body)
        try:
            response = self.handle_request(request)
        except Exception:
            response = Response.text("Internal Server Error", status=500)
        if not isinstance(response, Response):
            raise TypeError(
                "handle_request must return Response, " f"not {type(response).__name__}"
            )
        return response.to_wit()

    @abstractmethod
    def handle_request(self, request: Request) -> Response:
        """Handle one HTTP request."""
        raise NotImplementedError
