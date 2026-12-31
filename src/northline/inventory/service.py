"""Stock reservation rules."""

from __future__ import annotations

from northline.errors import InsufficientStockError, ValidationError
from northline.inventory.models import StockRecord
from northline.inventory.repository import InventoryRepository


class InventoryService:
    def __init__(self, repository: InventoryRepository) -> None:
        self._repository = repository

    def get_stock(self, sku: str) -> StockRecord:
        return self._repository.get(sku)

    def available(self, sku: str) -> int:
        return self.get_stock(sku).available

    def reserve_stock(self, sku: str, quantity: int) -> StockRecord:
        if quantity < 1:
            raise ValidationError("Quantity must be >= 1")
        record = self.get_stock(sku)
        if quantity > record.available:
            raise InsufficientStockError(
                f"Insufficient stock for {record.sku}: requested {quantity}, available {record.available}"
            )
        record.reserved += quantity
        return record

    def release_stock(self, sku: str, quantity: int) -> StockRecord:
        if quantity < 1:
            raise ValidationError("Quantity must be >= 1")
        record = self.get_stock(sku)
        if quantity > record.reserved:
            raise ValidationError(
                f"Cannot release {quantity} of {record.sku}: reserved {record.reserved}"
            )
        record.reserved -= quantity
        return record

    def list_stock(self) -> list[StockRecord]:
        return self._repository.list_all()
