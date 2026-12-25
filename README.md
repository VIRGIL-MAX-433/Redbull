# E-commerce data pipeline sample

This sample connects the same e-commerce orders CSV across the data, handbook, Python, Databricks notebook, and test folders.

## Folder map

- `data/ecommerce_orders.csv`: shared example order-line data.
- `handbooks/ecommerce-data-handbook.md`: schema, rules, and folder responsibilities.
- `src/ecommerce_pipeline.py`: standard-library Python ETL and command-line entry point.
- `notebooks/ecommerce_revenue.py`: Databricks notebook source using Spark and the same CSV.
- `tests/test_ecommerce_pipeline.py`: tests expected totals against the shared CSV.
- `.github/workflows/ci.yml`: runs tests and syntax checks, validates the Databricks Asset Bundle, and publishes it as a workflow artifact.
- `.github/workflows/cd.yml`: downloads the bundle from a successful CI run on `develop` and deploys it to Databricks.
- `databricks.yml`: defines the Databricks Asset Bundle and production workspace destination.

## Run locally

Requires Python 3.10 or later. From the repository root:

```powershell
python -m src.ecommerce_pipeline --input data/ecommerce_orders.csv --output output/category_summary.csv
python -m unittest discover -s tests -v
```

## Run the Databricks notebook

Import or open `notebooks/ecommerce_revenue.py` in a Databricks Git folder and run it on a cluster with Spark. Its `input_path` widget defaults to `../data/ecommerce_orders.csv`, relative to the notebook's working directory. Set the widget to another readable CSV path when using a cloud location. The notebook displays a category summary; it does not write to a production destination.

## Deploy to Databricks

CI packages `databricks.yml`, `notebooks/`, and `data/` into the `databricks-bundle` artifact after tests and bundle validation pass. CD downloads that artifact from the successful CI run and deploys it; pull requests never deploy. CD runs only after successful CI for `develop`.

Configure these repository secrets in GitHub before deploying:

- `DATABRICKS_HOST`: the workspace URL, such as `https://<workspace-host>`.
- `DATABRICKS_TOKEN`: a Databricks access token with permission to deploy bundles to the target workspace.

The bundle deploys notebooks and data under `/Shared/ecommerce-revenue` and keeps bundle state under `/Shared/.bundle/ecommerce-revenue/prod`. Change `workspace.file_path` in `databricks.yml` to use another workspace destination. When running the notebook, set its `input_path` widget to the deployed data file's workspace path if the default relative path is not valid in the cluster.
