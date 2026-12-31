"""Invoice issuance from confirmed quotes."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from northline.billing.ledger import Ledger, LedgerEntry
from northline.clock import Clock
from northline.errors import NotFoundError, ValidationError

if TYPE_CHECKING:
    from northline.pricing.quotes import Quote


@dataclass
class Invoice:
    invoice_id: str
    order_id: str
    customer_id: str
    issued_on: date
    total: Decimal
    status: str = "unpaid"


class InvoiceService:
    def __init__(self, ledger: Ledger, clock: Clock) -> None:
        self._ledger = ledger
        self._clock = clock
        self._invoices: dict[str, Invoice] = {}
        self._by_order: dict[str, str] = {}
        self._next_id = 1

    def issue(self, order_id: str, customer_id: str, quote: Quote) -> Invoice:
        if order_id in self._by_order:
            raise ValidationError(f"Invoice already issued for {order_id}")
        invoice = Invoice(
            invoice_id=f"INV-{self._next_id:04d}",
            order_id=order_id,
            customer_id=customer_id,
            issued_on=self._clock.today(),
            total=quote.total,
        )
        self._next_id += 1
        self._invoices[invoice.invoice_id] = invoice
        self._by_order[order_id] = invoice.invoice_id
        self._ledger.record(
            LedgerEntry(
                invoice_id=invoice.invoice_id,
                order_id=order_id,
                customer_id=customer_id,
                amount=invoice.total,
                issued_on=invoice.issued_on,
                kind="issued",
            )
        )
        return invoice

    def get_invoice(self, invoice_id: str) -> Invoice:
        try:
            return self._invoices[invoice_id]
        except KeyError as exc:
            raise NotFoundError(f"Unknown invoice: {invoice_id}") from exc

    def invoice_for_order(self, order_id: str) -> Invoice:
        try:
            return self.get_invoice(self._by_order[order_id])
        except KeyError as exc:
            raise NotFoundError(f"No invoice for order: {order_id}") from exc

    def void_for_order(self, order_id: str) -> Invoice:
        invoice = self.invoice_for_order(order_id)
        if invoice.status == "void":
            raise ValidationError(f"Invoice {invoice.invoice_id} is already void")
        invoice.status = "void"
        self._ledger.record(
            LedgerEntry(
                invoice_id=invoice.invoice_id,
                order_id=order_id,
                customer_id=invoice.customer_id,
                amount=invoice.total,
                issued_on=self._clock.today(),
                kind="voided",
            )
        )
        return invoice

    def list_invoices(self) -> list[Invoice]:
        return [self._invoices[key] for key in sorted(self._invoices)]
