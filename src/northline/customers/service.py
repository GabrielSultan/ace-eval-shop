"""Customer lookups and account checks."""

from __future__ import annotations

from northline.customers.models import Customer
from northline.customers.repository import CustomerRepository
from northline.errors import ValidationError


class CustomerService:
    def __init__(self, repository: CustomerRepository) -> None:
        self._repository = repository

    def get_customer(self, customer_id: str) -> Customer:
        return self._repository.get(customer_id)

    def require_active_customer(self, customer_id: str) -> Customer:
        customer = self.get_customer(customer_id)
        if not customer.active:
            raise ValidationError(f"Customer {customer.customer_id} is inactive")
        return customer

    def list_customers(self, *, active_only: bool = True) -> list[Customer]:
        customers = self._repository.list_all()
        if active_only:
            customers = [customer for customer in customers if customer.active]
        return customers
