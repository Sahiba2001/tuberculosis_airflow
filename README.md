# Airflow Medical Data Pipeline

This project implements an ETL pipeline that:
- **Bronze Layer**: Ingests raw medical data (TB/tuberculosis datasets)
- **Silver Layer**: Transforms raw data into clean, standardized formats
- **Gold Layer**: Creates business-ready star schema for analytics

## Architecture

### Data Flow

```
Bronze (Raw) → Silver (Transformed) → Gold (Analytics Ready)
```

### Components

- **Apache Airflow**: Orchestrates the data pipeline with three main DAGs
- **Apache Spark**: Performs distributed data transformations
- **PostgreSQL**: Stores gold layer fact and dimension tables
- **Parquet**: Intermediate data storage format

## Project Structure

```
airflow-medical/
├── dags/                          
│   ├── bronze_dag.py             
│   ├── silver_dag.py             
standardization
│   └── golden_dag.py             
analytics
├── spark_jobs/                    
scripts
│   ├── silver_transform.py        
transformations
│   ├── golden_transform.py     
│   └── golden_stage_to_pg.py      
├── sql/                          
│   └── tb_merge.sql            
├── data/                         
│   ├── bronze/                 
│   ├── silver/                    
│   └── gold/                      
####       ├── dim_breakdown/      
│       ├── dim_indicator/
│       ├── dim_setting/
│       └── fact_tb_metrics/      
├── logs/                        
├── airflow.cfg                    
├── webserver_config.py            
├── start_scheduler.sh            
└── start_webserver.sh             
```

## Prerequisites

- Python 3.8+
- Apache Airflow 2.0+
- Apache Spark 3.0+
- PostgreSQL 12+
- Linux/WSL environment

## Installation

### 1. Install Python Dependencies

```bash
pip install apache-airflow apache-spark pandas numpy
```

### 2. Initialize Airflow Database

```bash
airflow db init
```

### 3. Create Airflow User

```bash
airflow users create \
  --username admin \
  --firstname Admin \
  --lastname User \
  --role Admin \
  --email admin@example.com
```

### 4. Configure PostgreSQL Connection

In Airflow UI or via CLI:
```bash
airflow connections add 'postgres_default' \
  --conn-type 'postgres' \
  --conn-host 'localhost' \
  --conn-user 'your_user' \
  --conn-password 'your_password' \
  --conn-port '5432' \
  --conn-schema 'medical_db'
```


### Starting Airflow

#### 1. Start the Scheduler

~/airflow-medical/start_scheduler.sh

#### 2. Start the Webserver

~/airflow-medical/start_webserver.sh

Access the Airflow UI at: `http://localhost:8080`

### Running DAGs

#### Bronze DAG (Data Ingestion)
Ingests raw TB datasets:
```bash
airflow dags trigger bronze_tb_dag
```

#### Silver DAG (Data Transformation)
Cleans and standardizes bronze data:
```bash
airflow dags trigger silver_tb_dag
```

#### Golden DAG (Analytics Layer)
Creates star schema and loads to PostgreSQL:
```bash
airflow dags trigger golden_tb_dag
```

### Manual Spark Job Execution

```bash
# Silver transformations
spark-submit spark_jobs/silver_transform.py

# Golden transformations
spark-submit spark_jobs/golden_transform.py

# Stage to PostgreSQL
spark-submit spark_jobs/golden_stage_to_pg.py
```

## DAGs Overview

### bronze_tb_dag
- **Task**: `download_tb_csv` - Downloads raw TB data
- **Schedule**: Manual trigger or scheduled interval
- **Output**: CSV files in `data/bronze/`

### silver_tb_dag
- **Task**: `silver_excel_to_parquet` - Converts and cleans data
- **Dependencies**: Requires bronze_tb_dag completion
- **Output**: Parquet files in `data/silver/rep_tb_parquet/`

### golden_tb_dag
- **Tasks**:
  - `golden_star_schema` - Creates dimensional and fact tables
  - `merge_into_final_tables` - Performs merge operations
  - `stage_to_postgres` - Loads data to PostgreSQL
- **Dependencies**: Requires silver_tb_dag completion
- **Output**: Gold layer tables and PostgreSQL staging


### Test

psql "postgresql://airflow_user:airflow123@localhost:5432/medical_dw" -c "select count(*) from dim_setting;"
psql "postgresql://airflow_user:airflow123@localhost:5432/medical_dw" -c "select count(*) from dim_indicator;"
psql "postgresql://airflow_user:airflow123@localhost:5432/medical_dw" -c "select count(*) from dim_breakdown;"
psql "postgresql://airflow_user:airflow123@localhost:5432/medical_dw" -c "select count(*) from fact_tb_metrics;"


## Expected:

dim_setting: 389
dim_indicator: 20
dim_breakdown: 1706
fact_tb_metrics: 56894