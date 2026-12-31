"""Catalog queries used by orders and the CLI."""

from __future__ import annotations

from northline.catalog.models import Product, normalize_sku
from northline.catalog.repository import CatalogRepository
from northline.errors import ValidationError


class CatalogService:
    def __init__(self, repository: CatalogRepository) -> None:
        self._repository = repository

    def get_product(self, sku: str) -> Product:
        return self._repository.get(sku)

    def require_active_product(self, sku: str) -> Product:
        product = self.get_product(sku)
        if not product.active:
            raise ValidationError(f"Product {product.sku} is inactive")
        return product

    def list_products(
        self,
        *,
        category: str | None = None,
        active_only: bool = True,
    ) -> list[Product]:
        products = self._repository.list_all()
        if category:
            wanted = category.strip().lower()
            products = [product for product in products if product.category == wanted]
        if active_only:
            products = [product for product in products if product.active]
        return products

    def search_products(self, query: str) -> list[Product]:
        needle = query.strip().lower()
        if not needle:
            raise ValidationError("Search query is empty")
        hits: list[Product] = []
        for product in self._repository.list_all():
            haystack = f"{product.sku} {product.name}".lower()
            if needle in haystack:
                hits.append(product)
        return hits

    def normalize_sku(self, sku: str) -> str:
        return normalize_sku(sku)
