"""Outgoing adapter: InventoryApiAdapter. Mock using TXT file storage.

In production, replace with HTTP client (httpx, requests, aiohttp, etc.)
calling the real external inventory API.
"""

from rage_business_core.core_types.result import Result
from rage_business_core.mocks.txt_file_repository import TxtFileRepository
from domain.entities.inventory_item import InventoryItem
from application.ports.inventory_api_port import InventoryApiPort


class InventoryApiAdapter(InventoryApiPort):
    """Mock inventory API using TXT file storage.

    Simulates an external inventory API by storing items in a TXT file.
    Replace with httpx/requests for real API calls.
    Just swap this class in kernel/container.py.
    """

    def __init__(self, file_path: str = "data/inventory_items.txt"):
        """Initialize with TXT file storage."""
        self._repo = TxtFileRepository(file_path, InventoryItem)
        self._seed_data()

    def _seed_data(self) -> None:
        """Seed with example data if empty."""
        all_result = self._repo.get_all()
        if all_result.is_ok() and len(all_result.unwrap()) == 0:
            self._repo.save(InventoryItem(id="item_001", current_quantity=50))
            self._repo.save(InventoryItem(id="item_002", current_quantity=100))
            self._repo.save(InventoryItem(id="item_003", current_quantity=25))

    def get_item(self, item_id: str) -> Result:
        """Get inventory item by ID."""
        result = self._repo.get(item_id)
        if result.is_ok() and result.unwrap() is None:
            return Result.err(f"Item '{item_id}' not found in inventory API")
        return result

    def update_quantity(self, item_id: str, new_quantity: int) -> Result:
        """Update item quantity."""
        get_result = self._repo.get(item_id)
        if get_result.is_err():
            return get_result
        if get_result.unwrap() is None:
            return Result.err(f"Item '{item_id}' not found")

        updated = InventoryItem(id=item_id, current_quantity=new_quantity)
        save_result = self._repo.save(updated)
        if save_result.is_err():
            return save_result
        return Result.ok(True)

    def get_all_items(self) -> Result:
        """Get all inventory items (for console display)."""
        return self._repo.get_all()
