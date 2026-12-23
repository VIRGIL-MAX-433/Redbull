import csv
import tempfile
import unittest
from pathlib import Path

from src.ecommerce_pipeline import run_pipeline, transform_orders


class EcommercePipelineTests(unittest.TestCase):
    def test_shared_sample_data_produces_expected_category_totals(self):
        repository_root = Path(__file__).resolve().parents[1]
        input_path = repository_root / "data" / "ecommerce_orders.csv"

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "category_summary.csv"
            summary = run_pipeline(input_path, output_path)

            with output_path.open(newline="", encoding="utf-8") as csv_file:
                written_rows = list(csv.DictReader(csv_file))

        self.assertEqual(
            summary,
            [
                {
                    "category": "Accessories",
                    "order_count": 1,
                    "units_sold": 2,
                    "revenue": "39.98",
                },
                {
                    "category": "Apparel",
                    "order_count": 2,
                    "units_sold": 2,
                    "revenue": "179.00",
                },
                {
                    "category": "Nutrition",
                    "order_count": 2,
                    "units_sold": 5,
                    "revenue": "60.00",
                },
            ],
        )
        self.assertEqual(len(written_rows), 3)
        self.assertEqual(
            {row["category"] for row in written_rows},
            {"Accessories", "Apparel", "Nutrition"},
        )

    def test_invalid_quantity_is_reported(self):
        order = {
            "order_id": "O-1001",
            "order_date": "2026-10-01",
            "customer_id": "C-001",
            "product": "Trail Bottle",
            "category": "Accessories",
            "quantity": "0",
            "unit_price": "19.99",
            "status": "shipped",
        }

        with self.assertRaisesRegex(ValueError, "quantity must be greater than zero"):
            transform_orders([order])


if __name__ == "__main__":
    unittest.main()
