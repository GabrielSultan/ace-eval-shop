# Northline

Northline is a wholesale ordering engine for independent retailers. It keeps a product catalog, customer accounts, warehouse stock, promotions, checkout, invoicing, and simple sales reports.

The package is pure Python and stores its working state in memory. Sample data lives in `data/`.

## Setup

```bash
python -m pip install -e ".[dev]"
```

## Run

```bash
python -m northline catalog list
python -m northline customers list
python -m northline quote --customer C100 --sku TEA-EARL --qty 3
python -m northline checkout --customer C200 --sku MUG-STONE --qty 2 --promo SPRING10
```

## Tests

```bash
python -m pytest
```

## Domain rules

- Money is stored with two decimal places, half-up rounding.
- SKUs and promotion codes are case-insensitive and stored in uppercase.
- Inactive products cannot be added to an order.
- Available stock is `on_hand - reserved`. Checkout reserves stock; cancel releases it.
- Customer tiers: `standard` 0%, `silver` 5%, `gold` 10% off merchandise.
- A promotion is valid through its `expires_on` date, inclusive.
- Promotion `min_subtotal` is checked against merchandise after the tier discount.
- Percent and fixed promotions apply only to eligible categories when categories are set.
- Tax is computed on taxable goods after discounts. Shipping is untaxed.
- Tax rates: FR 20%, BE 21%, DE 19%.
- Gold customers get free shipping. Other customers get free shipping when discounted merchandise reaches 250.00 EUR.
- Checkout fails when the order total exceeds the customer credit limit.
- Checkout is atomic: if any reservation fails, previous reservations are released.

## Layout

```text
src/northline/     application packages
data/              sample catalog, customers, stock, promotions
docs/              business rules and architecture notes
tests/             pytest suite, mirroring the packages
```
