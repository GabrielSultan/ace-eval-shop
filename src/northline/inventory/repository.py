"""In-memory inventory store."""

from __future__ import annotations

import json
from pathlib import Path

from northline.catalog.models import normalize_sku
from northline.errors import NotFoundError
from northline.inventory.models import StockRecord


class InventoryRepository:
    def __init__(self) -> None:
        self._stock: dict[str, StockRecord] = {}

    def put(self, record: StockRecord) -> None:
        self._stock[record.sku] = record

    def get(self, sku: str) -> StockRecord:
        key = normalize_sku(sku)
        try:
            return self._stock[key]
        except KeyError as exc:
            raise NotFoundError(f"No stock record for SKU: {key}") from exc

    def list_all(self) -> list[StockRecord]:
        return [self._stock[sku] for sku in sorted(self._stock)]

    @classmethod
    def from_json_file(cls, path: Path) -> InventoryRepository:
        payload = json.loads(path.read_text(encoding="utf-8"))
        repo = cls()
        for row in payload:
            repo.put(
                StockRecord(
                    sku=row["sku"],
                    on_hand=int(row["on_hand"]),
                    reserved=int(row.get("reserved", 0)),
                )
            )
        return repo
