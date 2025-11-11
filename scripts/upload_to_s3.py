import os
import boto3
from dotenv import load_dotenv

# Load environment variables
load_dotenv("config/.env")

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_REGION = os.getenv("AWS_REGION")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")

# Create an S3 client
s3 = boto3.client(
    "s3",
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    region_name=AWS_REGION
)

def upload_latest_json():
    # ✅ Use absolute path
    data_folder = "/mnt/d/youtube_elt_project/data"
    
    if not os.path.exists(data_folder):
        print(f"❌ Folder not found: {data_folder}")
        return

    files = [f for f in os.listdir(data_folder) if f.endswith(".json")]
    if not files:
        print("❌ No JSON files found in data folder")
        return

    latest_file = max(
        [os.path.join(data_folder, f) for f in files],
        key=os.path.getmtime
    )

    s3_key = os.path.basename(latest_file)
    print(f"Uploading {latest_file} → s3://{S3_BUCKET_NAME}/raw/{s3_key}")

    try:
        s3.upload_file(latest_file, S3_BUCKET_NAME, f"raw/{s3_key}")
        print("✅ Upload successful!")
    except Exception as e:
        print("❌ Upload failed:", e)

if __name__ == "__main__":
    upload_latest_json()
