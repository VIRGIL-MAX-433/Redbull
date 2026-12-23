# E-commerce data pipeline sample

This sample connects the same e-commerce orders CSV across the data, handbook, Python, Databricks notebook, and test folders.

## Folder map

- `data/ecommerce_orders.csv`: shared example order-line data.
- `handbooks/ecommerce-data-handbook.md`: schema, rules, and folder responsibilities.
- `src/ecommerce_pipeline.py`: standard-library Python ETL and command-line entry point.
- `notebooks/ecommerce_revenue.py`: Databricks notebook source using Spark and the same CSV.
- `tests/test_ecommerce_pipeline.py`: tests expected totals against the shared CSV.
- `.github/workflows/ci.yml`: runs tests and syntax checks for pushes and pull requests.

## Run locally

Requires Python 3.10 or later. From the repository root:

```powershell
python -m src.ecommerce_pipeline --input data/ecommerce_orders.csv --output output/category_summary.csv
python -m unittest discover -s tests -v
```

## Run the Databricks notebook

Import or open `notebooks/ecommerce_revenue.py` in a Databricks Git folder and run it on a cluster with Spark. Its `input_path` widget defaults to `../data/ecommerce_orders.csv`, relative to the notebook's working directory. Set the widget to another readable CSV path when using a cloud location. The notebook displays a category summary; it does not write to a production destination.

The workflow provides CI only. It does not connect to or deploy to Databricks. Add deployment after a workspace, target environment, and secure authentication have been set up.