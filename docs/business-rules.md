# Business rules

## Catalog

A product has a SKU, name, category, unit price, taxable flag, weight, and active flag. Search matches SKU or name, ignoring case.

## Customers

Each customer has a tier (`standard`, `silver`, `gold`), a tax region (`FR`, `BE`, `DE`), a credit limit, and an active flag. Inactive customers cannot check out.

## Inventory

Stock is tracked per SKU in warehouse `LYON`. `available = on_hand - reserved`. A reservation cannot exceed available stock.

## Pricing

1. Line subtotal = unit price × quantity.
2. Merchandise subtotal = sum of line subtotals.
3. Tier discount = merchandise × tier rate.
4. Promotion discount applies to eligible lines after the tier discount.
5. Tax applies to taxable goods after discounts.
6. Shipping depends on total weight, unless free-shipping rules apply.
7. Total = discounted merchandise + tax + shipping.

## Promotions

- `SPRING10`: 10% off, minimum 40.00 after tier discount, valid through 2026-06-30.
- `TEA5`: 5.00 off tea, minimum 20.00, valid through 2026-12-31.
- `OLDDEAL`: expired on 2026-01-31.
- `ONCE`: 20% off, one use only.

## Orders

Orders start as `draft`. Checkout confirms the order, reserves stock, records promotion usage, and issues an unpaid invoice. Cancel voids a confirmed order and releases reserved stock.
