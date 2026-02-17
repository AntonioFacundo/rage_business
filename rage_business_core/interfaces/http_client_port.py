"""HTTP client port. No implementation."""

from typing import Protocol, Optional, Dict, Any
from rage_business_core.core_types.result import Result


class HttpResponse:
    """Represents an HTTP response. No external deps."""

    __slots__ = ("status_code", "body", "headers")

    def __init__(self, status_code: int, body: Any = None, headers: Optional[Dict[str, str]] = None):
        self.status_code = status_code
        self.body = body
        self.headers = headers or {}

    @property
    def is_success(self) -> bool:
        return 200 <= self.status_code < 300

    def __repr__(self) -> str:
        return f"HttpResponse(status={self.status_code}, body={self.body!r})"


class HttpClientPort(Protocol):
    """Contract for outgoing HTTP calls. Implementations in platform/outgoing.

    Required methods:
        - get(url, headers?) -> Result[HttpResponse, str]
        - post(url, body?, headers?) -> Result[HttpResponse, str]
        - put(url, body?, headers?) -> Result[HttpResponse, str]
        - patch(url, body?, headers?) -> Result[HttpResponse, str]
        - delete(url, headers?) -> Result[HttpResponse, str]
    """

    def get(self, url: str, headers: Optional[Dict[str, str]] = None) -> Result[HttpResponse, str]:
        """HTTP GET request."""
        raise NotImplementedError(f"{type(self).__name__} must implement get(url)")

    def post(self, url: str, body: Any = None, headers: Optional[Dict[str, str]] = None) -> Result[HttpResponse, str]:
        """HTTP POST request."""
        raise NotImplementedError(f"{type(self).__name__} must implement post(url, body)")

    def put(self, url: str, body: Any = None, headers: Optional[Dict[str, str]] = None) -> Result[HttpResponse, str]:
        """HTTP PUT request."""
        raise NotImplementedError(f"{type(self).__name__} must implement put(url, body)")

    def patch(self, url: str, body: Any = None, headers: Optional[Dict[str, str]] = None) -> Result[HttpResponse, str]:
        """HTTP PATCH request."""
        raise NotImplementedError(f"{type(self).__name__} must implement patch(url, body)")

    def delete(self, url: str, headers: Optional[Dict[str, str]] = None) -> Result[HttpResponse, str]:
        """HTTP DELETE request."""
        raise NotImplementedError(f"{type(self).__name__} must implement delete(url)")
