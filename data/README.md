This folder is used as a lightweight staging area for the pipeline.

Airflow writes:
- `data/raw/products_<ds>.json`
- `data/processed/products_<ds>.json`

The Docker Compose setup mounts this directory into the Airflow containers.
