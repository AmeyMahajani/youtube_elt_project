from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime
import os
from dotenv import load_dotenv

# ✅ 1. Explicitly load .env (absolute path)
env_path = "/home/mahajani/airflow/.env"
if os.path.exists(env_path):
    load_dotenv(env_path)
else:
    print(f"⚠️ .env file not found at {env_path}")

# ✅ 2. Debug print to verify env variables loaded
print("Loaded ENV variables:")
for var in [
    "SNOWFLAKE_USER", "SNOWFLAKE_PASSWORD", "SNOWFLAKE_ACCOUNT",
    "SNOWFLAKE_WAREHOUSE", "SNOWFLAKE_DATABASE", "SNOWFLAKE_SCHEMA"
]:
    print(f"  {var} = {os.getenv(var)}")

default_args = {
    'owner': 'amey',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
}

with DAG(
    dag_id='youtube_etl_dag',
    default_args=default_args,
    description='YouTube ETL pipeline: extract → upload_to_s3 → transform → load_to_snowflake',
    schedule_interval=None,
    start_date=datetime(2025, 10, 1),
    catchup=False,
    tags=['youtube', 'etl'],
) as dag:

    # 1️⃣ Extract YouTube data
    extract_youtube_data = BashOperator(
        task_id='extract_youtube_data',
        bash_command='python /mnt/d/youtube_elt_project/scripts/extract_youtube_api.py'
    )

    # 2️⃣ Upload to S3
    upload_to_s3 = BashOperator(
        task_id='upload_to_s3',
        bash_command='python /mnt/d/youtube_elt_project/scripts/upload_to_s3.py'
    )

    # 3️⃣ Load data into Snowflake (raw)
    load_to_snowflake = BashOperator(
        task_id='load_to_snowflake',
        bash_command='python /mnt/d/youtube_elt_project/scripts/load_to_snowflake.py'
    )

 



    extract_youtube_data >> upload_to_s3 >> load_to_snowflake
