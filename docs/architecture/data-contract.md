# Phase 1 synthetic data contract

## Dataset

`synthetic-monthly-sales-v1` is generated deterministically by the API. It contains 36 aggregated records: one row per product and calendar month for January through December 2025. All product names, prices, units, orders, and returns are synthetic.

| Field | Type | Definition |
|---|---|---|
| `month` | `YYYY-MM` string | Calendar month for the aggregate |
| `product` | string | One of three fixed synthetic product names |
| `units_sold` | integer | Synthetic units sold during the month |
| `revenue_cents` | integer | Synthetic gross revenue in cents, derived from units and a fixed product price |
| `orders` | integer | Synthetic order count for the aggregate |
| `returned_orders` | integer | Synthetic returned-order count; constrained to `0 <= returned_orders <= orders` |

The API checks that records have no missing fields, non-negative counts/revenue, positive order counts, valid return counts, and unique `(month, product)` keys. These checks cover only the hard-coded demo fixture.

## Supported metrics

- **Total gross revenue:** sum `revenue_cents` across all records, divided by 100.
- **Monthly gross revenue:** sum `revenue_cents` by `month`, divided by 100.
- **Highest-revenue product:** product with the largest summed gross revenue; ties are ordered by product name.
- **Return rate:** sum of `returned_orders` divided by the sum of `orders`, multiplied by 100. It is not a unit-level return rate.
- **Latest month-over-month change:** compares December 2025 gross revenue with November 2025 gross revenue. The percent change uses November as the denominator.

All reported values are descriptive sample calculations. They do not identify causes, forecast future values, or represent actual business performance.

## Query preview boundary

The UI shows SQL-shaped examples matching these metric definitions. They are explanatory previews only: the API has no database driver, SQL parser, or query engine and never executes the displayed text.
