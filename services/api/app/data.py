from dataclasses import dataclass
from datetime import date


MONTHS = tuple(date(2025, month, 1).strftime("%Y-%m") for month in range(1, 13))
PRODUCTS = ("Product Alpha", "Product Beta", "Product Gamma")
MONTHLY_ADJUSTMENTS = (0, 2, 1, -2, 3, 5, 2, 6, 8, 4, 9, 12)
PRODUCT_CONFIG = (
    ("Product Alpha", 84, 2, 2_450),
    ("Product Beta", 61, 1, 3_200),
    ("Product Gamma", 43, 2, 1_800),
)


@dataclass(frozen=True)
class SalesRecord:
    month: str
    product: str
    units_sold: int
    revenue_cents: int
    orders: int
    returned_orders: int


def load_demo_sales() -> tuple[SalesRecord, ...]:
    records: list[SalesRecord] = []
    for month_index, month in enumerate(MONTHS):
        for product_index, (product, base_units, growth, price_cents) in enumerate(
            PRODUCT_CONFIG
        ):
            units_sold = (
                base_units
                + month_index * growth
                + MONTHLY_ADJUSTMENTS[month_index]
            )
            orders = (units_sold + 1) // 2
            returned_orders = (month_index + product_index) % 4
            records.append(
                SalesRecord(
                    month=month,
                    product=product,
                    units_sold=units_sold,
                    revenue_cents=units_sold * price_cents,
                    orders=orders,
                    returned_orders=returned_orders,
                )
            )
    return tuple(records)


def inspect_demo_sales(
    records: tuple[SalesRecord, ...],
) -> tuple[int, int, int]:
    missing_values = sum(
        any(value is None for value in record.__dict__.values())
        for record in records
    )
    invalid_rows = sum(
        record.units_sold < 0
        or record.revenue_cents < 0
        or record.orders < 1
        or record.returned_orders < 0
        or record.returned_orders > record.orders
        for record in records
    )
    keys = [(record.month, record.product) for record in records]
    duplicate_keys = len(keys) - len(set(keys))
    return missing_values, invalid_rows, duplicate_keys
