"""Outgoing adapter: OrderTxtRepository. TXT file storage for Order."""

from rage_business_core.mocks.txt_file_repository import TxtFileRepository
from domain.entities.order import Order


class OrderTxtRepository(TxtFileRepository):
    """TXT file repository for Order.

    Stores data in data/orders.txt as JSON lines.
    Replace with SQLAlchemy, Django ORM, MongoDB, etc.
    Just swap this class in kernel/container.py.
    """

    def __init__(self, file_path: str = "data/orders.txt"):
        super().__init__(file_path, Order)
