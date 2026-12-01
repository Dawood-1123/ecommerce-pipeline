import os

import boto3
from dotenv import load_dotenv

load_dotenv()

BUCKET_NAME = os.environ["AWS_BUCKET_NAME"]
# Resolved from this file so it works from any cwd, locally and in the Airflow container
RAW_DATA_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "raw_data")

s3 = boto3.client("s3", region_name=os.getenv("AWS_DEFAULT_REGION", "us-east-1"))

for filename in sorted(os.listdir(RAW_DATA_FOLDER)):
    if filename.endswith(".csv"):
        s3.upload_file(os.path.join(RAW_DATA_FOLDER, filename), BUCKET_NAME, f"olist/{filename}")
        print(f"Uploaded: {filename}")

print("All files uploaded successfully!")
