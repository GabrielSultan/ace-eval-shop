"""In-memory customer store."""

from __future__ import annotations

import json
from pathlib import Path

from northline.customers.models import Customer, normalize_customer_id
from northline.errors import NotFoundError


class CustomerRepository:
    def __init__(self) -> None:
        self._customers: dict[str, Customer] = {}

    def add(self, customer: Customer) -> None:
        self._customers[customer.customer_id] = customer

    def get(self, customer_id: str) -> Customer:
        key = normalize_customer_id(customer_id)
        try:
            return self._customers[key]
        except KeyError as exc:
            raise NotFoundError(f"Unknown customer: {key}") from exc

    def list_all(self) -> list[Customer]:
        return [self._customers[key] for key in sorted(self._customers)]

    @classmethod
    def from_json_file(cls, path: Path) -> CustomerRepository:
        payload = json.loads(path.read_text(encoding="utf-8"))
        repo = cls()
        for row in payload:
            repo.add(
                Customer(
                    customer_id=row["customer_id"],
                    name=row["name"],
                    tier=row["tier"],
                    tax_region=row["tax_region"],
                    credit_limit=row["credit_limit"],
                    active=bool(row.get("active", True)),
                )
            )
        return repo
