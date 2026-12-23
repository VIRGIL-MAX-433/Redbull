# E-commerce orders data handbook

## Purpose

The sample pipeline turns order-line data into a revenue summary by product category. The same source file, `data/ecommerce_orders.csv`, is used by the Python pipeline, the Databricks notebook, and the tests.

## Source schema

| Column | Meaning | Example | Rules |
| --- | --- | --- | --- |
| `order_id` | Unique order identifier | `O-1001` | Required |
| `order_date` | Date the order was placed | `2026-10-01` | Required, ISO `YYYY-MM-DD` |
| `customer_id` | Customer identifier | `C-001` | Required |
| `product` | Product name | `Trail Bottle` | Required |
| `category` | Product category | `Accessories` | Required |
| `quantity` | Units ordered | `2` | Positive whole number |
| `unit_price` | Price per unit | `19.99` | Non-negative decimal |
| `status` | Current order status | `shipped` | Required; `cancelled` rows are excluded |

Each CSV row represents one product line in an order. Monetary values are in the sample's currency units; a currency is intentionally not assumed.

## Transformation and output

1. Validate required columns and values.
2. Exclude orders whose status is `cancelled` (case-insensitive).
3. Calculate line revenue as `quantity * unit_price`, rounded to two decimal places.
4. Group by category and produce:
   - `order_count`: distinct orders in the category
   - `units_sold`: sum of quantities
   - `revenue`: sum of line revenue

The output CSV columns are `category,order_count,units_sold,revenue`, sorted by category.

## Folder responsibilities

- `data/`: shared example input.
- `handbooks/`: data contract and business rules.
- `src/`: reusable, testable Python transformation and CLI.
- `notebooks/`: Databricks/Spark implementation using the same input.
- `tests/`: checks the Python output against expected totals from the shared input.

For a real Databricks job, place source data in an approved cloud location or Unity Catalog volume and set the notebook's `input_path` widget to that location. Do not commit customer data, credentials, or production secrets to Git.
