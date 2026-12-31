# Architecture

Northline is split by business capability. `northline.app.NorthlineApp` wires the repositories and services. The CLI is a thin adapter over that facade.

```text
cli / app
  orders.checkout
    catalog.service
    customers.service
    inventory.service
    pricing.quotes
      pricing.discounts
      pricing.tax
      promotions.service
      shipping.service
    billing.invoices
    billing.ledger
  reports.sales
```

Repositories own in-memory records. Services enforce the domain rules. Pricing never mutates stock or orders; checkout is the only write path that confirms an order.

The clock is injected so promotion expiry and invoice dates stay deterministic in tests.
