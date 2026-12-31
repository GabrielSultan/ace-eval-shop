"""Append-only invoice ledger."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class LedgerEntry:
    invoice_id: str
    order_id: str
    customer_id: str
    amount: Decimal
    issued_on: date
    kind: str


class Ledger:
    def __init__(self) -> None:
        self._entries: list[LedgerEntry] = []

    def record(self, entry: LedgerEntry) -> None:
        self._entries.append(entry)

    def entries(self) -> list[LedgerEntry]:
        return list(self._entries)

    def total_billed(self) -> Decimal:
        issued = sum((entry.amount for entry in self._entries if entry.kind == "issued"), start=Decimal("0.00"))
        voided = sum((entry.amount for entry in self._entries if entry.kind == "voided"), start=Decimal("0.00"))
        return issued - voided
