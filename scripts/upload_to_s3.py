import boto3
import os
from dotenv import load_dotenv

load_dotenv()

AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
BUCKET_NAME = os.getenv("AWS_BUCKET_NAME")
RAW_DATA_FOLDER = 'raw_data'

s3 = boto3.client(
    's3',
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
    region_name='us-east-1'
)

for filename in os.listdir(RAW_DATA_FOLDER):
    if filename.endswith('.csv'):
        file_path = os.path.join(RAW_DATA_FOLDER, filename)
        s3.upload_file(file_path, BUCKET_NAME, f'olist/{filename}')
        print(f'Uploaded: {filename}')

print('All files uploaded successfully!') 