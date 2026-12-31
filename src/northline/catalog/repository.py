"""In-memory catalog store."""

from __future__ import annotations

import json
from pathlib import Path

from northline.catalog.models import Product, normalize_sku
from northline.errors import NotFoundError


class CatalogRepository:
    def __init__(self) -> None:
        self._products: dict[str, Product] = {}

    def add(self, product: Product) -> None:
        self._products[product.sku] = product

    def get(self, sku: str) -> Product:
        key = normalize_sku(sku)
        try:
            return self._products[key]
        except KeyError as exc:
            raise NotFoundError(f"Unknown SKU: {key}") from exc

    def list_all(self) -> list[Product]:
        return [self._products[sku] for sku in sorted(self._products)]

    @classmethod
    def from_json_file(cls, path: Path) -> CatalogRepository:
        payload = json.loads(path.read_text(encoding="utf-8"))
        repo = cls()
        for row in payload:
            repo.add(
                Product(
                    sku=row["sku"],
                    name=row["name"],
                    category=row["category"],
                    unit_price=row["unit_price"],
                    taxable=bool(row["taxable"]),
                    weight_kg=row["weight_kg"],
                    active=bool(row.get("active", True)),
                )
            )
        return repo
