"""Mock HTTP client: returns pre-configured responses.

Replace with: httpx, requests, aiohttp, etc.
"""

from typing import Dict, Any, Optional, List, Tuple
from rage_business_core.core_types.result import Result
from rage_business_core.interfaces.http_client_port import HttpResponse


class MockHttpClient:
    """Mock HTTP client that returns pre-configured responses.

    Usage:
        client = MockHttpClient()
        client.stub("GET", "https://api.example.com/items/1",
                     HttpResponse(200, {"id": "1", "name": "Widget"}))

        result = client.get("https://api.example.com/items/1")
        response = result.unwrap()  # HttpResponse(200, {"id": "1", ...})
    """

    def __init__(self) -> None:
        self._stubs: Dict[str, HttpResponse] = {}
        self._calls: List[Tuple[str, str, Any]] = []
        self._default_response = HttpResponse(200, {"mock": True})

    def stub(self, method: str, url: str, response: HttpResponse) -> None:
        """Configure a response for a specific method + URL."""
        key = f"{method.upper()}:{url}"
        self._stubs[key] = response

    def set_default_response(self, response: HttpResponse) -> None:
        """Set default response for unstubbed calls."""
        self._default_response = response

    def _do_request(self, method: str, url: str, body: Any = None,
                    headers: Optional[Dict[str, str]] = None) -> Result:
        """Execute mock request."""
        try:
            self._calls.append((method, url, body))
            key = f"{method}:{url}"
            response = self._stubs.get(key, self._default_response)
            return Result.ok(response)
        except Exception as e:
            return Result.err(str(e))

    def get(self, url: str, headers: Optional[Dict[str, str]] = None) -> Result:
        return self._do_request("GET", url, headers=headers)

    def post(self, url: str, body: Any = None, headers: Optional[Dict[str, str]] = None) -> Result:
        return self._do_request("POST", url, body, headers)

    def put(self, url: str, body: Any = None, headers: Optional[Dict[str, str]] = None) -> Result:
        return self._do_request("PUT", url, body, headers)

    def patch(self, url: str, body: Any = None, headers: Optional[Dict[str, str]] = None) -> Result:
        return self._do_request("PATCH", url, body, headers)

    def delete(self, url: str, headers: Optional[Dict[str, str]] = None) -> Result:
        return self._do_request("DELETE", url, headers=headers)

    def get_calls(self) -> List[Tuple[str, str, Any]]:
        """Get all calls made (for assertions)."""
        return self._calls.copy()

    def clear_calls(self) -> None:
        """Clear call history."""
        self._calls.clear()
