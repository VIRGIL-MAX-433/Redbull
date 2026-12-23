from __future__ import annotations

import argparse
import csv
from collections.abc import Iterable, Mapping
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

REQUIRED_COLUMNS = {
    "order_id",
    "order_date",
    "customer_id",
    "product",
    "category",
    "quantity",
    "unit_price",
    "status",
}
SUMMARY_COLUMNS = ("category", "order_count", "units_sold", "revenue")


def read_orders(path: str | Path) -> list[dict[str, str]]:
    with Path(path).open(newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        missing_columns = REQUIRED_COLUMNS - set(reader.fieldnames or ())
        if missing_columns:
            raise ValueError(
                f"Input CSV is missing columns: {', '.join(sorted(missing_columns))}"
            )
        return list(reader)


def transform_orders(
    orders: Iterable[Mapping[str, object]],
) -> list[dict[str, str | int]]:
    transformed = []
    for row_number, order in enumerate(orders, start=1):
        status = str(order.get("status", "")).strip().lower()
        if not status:
            raise ValueError(f"Order row {row_number}: status is required")
        if status == "cancelled":
            continue

        values: dict[str, str] = {}
        for field in ("order_id", "order_date", "customer_id", "product", "category"):
            value = str(order.get(field, "")).strip()
            if not value:
                raise ValueError(f"Order row {row_number}: {field} is required")
            values[field] = value

        try:
            normalized_date = date.fromisoformat(values["order_date"]).isoformat()
            quantity = int(str(order.get("quantity", "")).strip())
            unit_price = Decimal(str(order.get("unit_price", "")).strip())
        except (ValueError, InvalidOperation) as error:
            raise ValueError(
                f"Order row {row_number}: invalid date, quantity, or unit_price"
            ) from error

        if quantity <= 0:
            raise ValueError(f"Order row {row_number}: quantity must be greater than zero")
        if not unit_price.is_finite() or unit_price < 0:
            raise ValueError(
                f"Order row {row_number}: unit_price must be a non-negative number"
            )

        revenue = (unit_price * quantity).quantize(Decimal("0.01"))
        transformed.append(
            {
                **values,
                "order_date": normalized_date,
                "quantity": quantity,
                "revenue": f"{revenue:.2f}",
            }
        )
    return transformed


def summarize_by_category(
    orders: Iterable[Mapping[str, object]],
) -> list[dict[str, str | int]]:
    totals: dict[str, dict[str, object]] = {}
    for order in orders:
        category = str(order["category"])
        if category not in totals:
            totals[category] = {
                "order_ids": set(),
                "units_sold": 0,
                "revenue": Decimal("0.00"),
            }
        totals[category]["order_ids"].add(str(order["order_id"]))
        totals[category]["units_sold"] += int(order["quantity"])
        totals[category]["revenue"] += Decimal(str(order["revenue"]))

    return [
        {
            "category": category,
            "order_count": len(totals[category]["order_ids"]),
            "units_sold": totals[category]["units_sold"],
            "revenue": f'{totals[category]["revenue"]:.2f}',
        }
        for category in sorted(totals)
    ]


def run_pipeline(
    input_path: str | Path, output_path: str | Path
) -> list[dict[str, str | int]]:
    orders = transform_orders(read_orders(input_path))
    summary = summarize_by_category(orders)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=SUMMARY_COLUMNS)
        writer.writeheader()
        writer.writerows(summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Summarize e-commerce revenue by category."
    )
    parser.add_argument("--input", required=True, help="Path to the orders CSV file.")
    parser.add_argument("--output", required=True, help="Path for the category summary CSV.")
    args = parser.parse_args()

    summary = run_pipeline(args.input, args.output)
    print(f"Wrote {len(summary)} category summaries to {args.output}")


if __name__ == "__main__":
    main()
