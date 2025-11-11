import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import boto3
import snowflake.connector


from config.config import (
    AWS_ACCESS_KEY_ID,
    AWS_SECRET_ACCESS_KEY,
    AWS_REGION,
    S3_BUCKET_NAME,
    SNOWFLAKE_USER,
    SNOWFLAKE_PASSWORD,
    SNOWFLAKE_ACCOUNT,
    SNOWFLAKE_WAREHOUSE,
    SNOWFLAKE_DATABASE,
    SNOWFLAKE_SCHEMA,
)

# ------------------------------
# 1️⃣ Connect to Snowflake
# ------------------------------
conn = snowflake.connector.connect(
    user=SNOWFLAKE_USER,
    password=SNOWFLAKE_PASSWORD,
    account=SNOWFLAKE_ACCOUNT,
    warehouse=SNOWFLAKE_WAREHOUSE,
    database=SNOWFLAKE_DATABASE,
    schema=SNOWFLAKE_SCHEMA,
)
cursor = conn.cursor()
print("✅ Connected to Snowflake")

# ------------------------------
# 2️⃣ Ensure staging table exists
# ------------------------------
cursor.execute("""
CREATE OR REPLACE TABLE youtube_raw (
    raw VARIANT
);
""")
print("✅ youtube_raw staging table is ready")

# ------------------------------
# 3️⃣ Ensure final clean table exists
# ------------------------------
cursor.execute("""
CREATE OR REPLACE TABLE youtube_trending (
    video_id STRING,
    title STRING,
    channel_title STRING,
    published_at TIMESTAMP_NTZ,
    view_count NUMBER,
    like_count NUMBER,
    comment_count NUMBER,
    category_id STRING,
    tags ARRAY,
    raw VARIANT
);
""")
print("✅ youtube_trending clean table is ready")

# ------------------------------
# 4️⃣ Find latest JSON file in S3
# ------------------------------
s3 = boto3.client(
    "s3",
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    region_name=AWS_REGION,
)

response = s3.list_objects_v2(Bucket=S3_BUCKET_NAME, Prefix="raw/")
if "Contents" not in response:
    print("❌ No files found in your S3 bucket.")
    exit()

latest = max(response["Contents"], key=lambda x: x["LastModified"])
latest_key = latest["Key"]
latest_file_path = f"s3://{S3_BUCKET_NAME}/{latest_key}"
print(f"📂 Latest file found in S3: {latest_file_path}")

# ------------------------------
# 5️⃣ Load raw JSON into staging table
# ------------------------------
copy_raw_sql = f"""
COPY INTO youtube_raw
FROM '{latest_file_path}'
CREDENTIALS=(
  AWS_KEY_ID='{AWS_ACCESS_KEY_ID}'
  AWS_SECRET_KEY='{AWS_SECRET_ACCESS_KEY}'
)
FILE_FORMAT=(TYPE=JSON STRIP_OUTER_ARRAY=TRUE)
ON_ERROR='CONTINUE';
"""
cursor.execute(copy_raw_sql)
print("✅ Raw JSON data loaded into youtube_raw")

# ------------------------------
# 6️⃣ Transform JSON → Clean Table
# ------------------------------
transform_sql = """
INSERT OVERWRITE INTO youtube_trending
SELECT
    value:id.videoId::string AS video_id,
    value:snippet.title::string AS title,
    value:snippet.channelTitle::string AS channel_title,
    value:snippet.publishedAt::timestamp_ntz AS published_at,
    value:statistics.viewCount::number AS view_count,
    value:statistics.likeCount::number AS like_count,
    value:statistics.commentCount::number AS comment_count,
    value:snippet.categoryId::string AS category_id,
    value:snippet.tags::array AS tags,
    value AS raw
FROM youtube_raw,
LATERAL FLATTEN(input => raw:items);
"""
cursor.execute(transform_sql)
print("✅ Transformed and loaded data into youtube_trending")

# ------------------------------
# 7️⃣ Cleanup
# ------------------------------
cursor.close()
conn.close()
print("🔒 Connection closed successfully")
