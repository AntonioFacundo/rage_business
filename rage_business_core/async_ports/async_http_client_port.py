"""Async HTTP client port. No implementation."""

from typing import Protocol, Optional, Dict, Any
from rage_business_core.core_types.result import Result
from rage_business_core.interfaces.http_client_port import HttpResponse


class AsyncHttpClientPort(Protocol):
    """Async contract for outgoing HTTP calls. Implementations in platform/outgoing.

    Required methods (all async):
        - get(url, headers?) -> Result[HttpResponse, str]
        - post(url, body?, headers?) -> Result[HttpResponse, str]
        - put(url, body?, headers?) -> Result[HttpResponse, str]
        - patch(url, body?, headers?) -> Result[HttpResponse, str]
        - delete(url, headers?) -> Result[HttpResponse, str]

    Replace with: httpx.AsyncClient, aiohttp, etc.
    """

    async def get(self, url: str, headers: Optional[Dict[str, str]] = None) -> Result[HttpResponse, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async get(url)")

    async def post(self, url: str, body: Any = None, headers: Optional[Dict[str, str]] = None) -> Result[HttpResponse, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async post(url, body)")

    async def put(self, url: str, body: Any = None, headers: Optional[Dict[str, str]] = None) -> Result[HttpResponse, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async put(url, body)")

    async def patch(self, url: str, body: Any = None, headers: Optional[Dict[str, str]] = None) -> Result[HttpResponse, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async patch(url, body)")

    async def delete(self, url: str, headers: Optional[Dict[str, str]] = None) -> Result[HttpResponse, str]:
        raise NotImplementedError(f"{type(self).__name__} must implement async delete(url)")
