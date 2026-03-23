# E-commerce Data Pipeline (Airflow + PostgreSQL + pgAdmin)

## Project Overview
This project is an end-to-end data engineering pipeline that:
1. **Extracts** product data from a public API (`https://fakestoreapi.com/products`)
2. **Transforms** the dataset using **Pandas** (cleaning, normalization, schema shaping)
3. **Loads** the results into **PostgreSQL** using **idempotent upserts** (`ON CONFLICT (id)`)

The entire system runs on **Docker** and is orchestrated by **Apache Airflow** with a daily schedule.

## Architecture

```text
                docker-compose up
        +-----------------------------------+
        |                                   |
        v                                   v
  +-------------+                   +------------------+
  | Airflow Web |                   |  PostgreSQL      |
  | Server (UI) |                   | (Docker)         |
  +------+------+                   +---------+--------+
         |                                         ^
         v                                         |
  +-------------------+                            |
  | Airflow Scheduler |                            |
  | runs DAG daily     |                            |
  +----+--------+-----+                            |
       |        |                                   |
       |        |                                   |
       v        v                                   |
  +--------+  +----------------+                  |
  |Extract |  | Transform (Pandas) |           |
  +--------+  +----------------+                  |
       |             |                            |
       +-------------+---------------------------->+
                         Load (psycopg2 upsert)

                 pgAdmin UI
                      |
                      v
               http://localhost:5050
```

## Data Model (PostgreSQL)
Target table: `public.products`

Schema (key fields):
- `id` (primary key)
- `title`
- `price` (numeric(10,2))
- `category`
- `description`

Idempotency:
- `id` is the primary key
- `load_task` uses `INSERT ... ON CONFLICT (id) DO UPDATE` to avoid duplicates

## Folder Structure
- `dags/` Airflow DAG definition
- `scripts/` ETL logic (extract/transform/load + DB utilities)
- `data/` local staging area mounted into containers
- `config/` shared configuration reader (`.env` -> typed settings)
- `docker/` Dockerfile for the Airflow container
- `requirements.txt` Python dependencies

## Setup Instructions
1. Make sure Docker Desktop is running.
2. Open a terminal in the project folder (`E-commerce Data Pipeline`).

## Run the Project
Run everything with one command:
```bash
docker-compose up --build
```

After startup:
- Airflow UI: `http://localhost:8080`
- Login: `jyothish / jyothish`
- pgAdmin: `http://localhost:5050`
- pgAdmin login: `jyothish@admin.com / jyothish`

The DAG is:
- `ecommerce_products_pipeline`

## How to Verify
1. In the Airflow UI, trigger the DAG once (or wait for the daily schedule).
2. Check the Postgres container logs for ETL success.
3. Connect to Postgres (credentials from `.env`) and query:
```sql
SELECT * FROM products;
-- or:
SELECT id, title, price, category
FROM public.products
ORDER BY id DESC
LIMIT 10;
```

## Operational Notes (Production-Ready Practices)
- Airflow task retries with exponential backoff (`retries=3`)
- Basic error handling with exception logging in each task
- Clear separation of responsibilities:
  - `scripts/extract_products.py`
  - `scripts/transform_products.py`
  - `scripts/load_products.py`
- Environment-driven configuration via `.env`

## PostgreSQL Credentials
- Host: `localhost`
- Port: `5432`
- Database: `ecommerce`
- User: `jyothish`
- Password: `jyothish`

## Database Viewer (Adminer)

Access:
`http://localhost:8081`

Login details:
- System: `PostgreSQL`
- Server: `postgres`
- Username: `jyothish`
- Password: `jyothish`
- Database: `ecommerce`

Note:
- `pgAdmin` is a full-featured PostgreSQL management tool (more advanced features/workflows).
- `Adminer` is a lightweight single-page DB UI that is quicker for simple table/data checks.

