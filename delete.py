import boto3
import os

# Load credentials from environment variables
aws_access_key = os.getenv('AWS_MB_ACCESS_KEY_ID')
aws_secret_key = os.getenv('AWS_MB_SECRET_KEY')
region_name = os.getenv('AWS_REGION', 'us-east-1')

# Initialize the S3 client
s3_client = boto3.client(
    's3', 
    aws_access_key_id=aws_access_key, 
    aws_secret_access_key=aws_secret_key, 
    region_name=region_name
)

# List all buckets
buckets = s3_client.list_buckets()

empty_buckets = []

# Function to check and delete empty folders
def delete_empty_folders(bucket_name):
    paginator = s3_client.get_paginator('list_objects_v2')
    pages = paginator.paginate(Bucket=bucket_name)

    empty_folders = []

    for page in pages:
        if 'Contents' not in page:
            continue
        for obj in page['Contents']:
            key = obj['Key']
            # Add folders (objects with / at the end) to list
            if key.endswith('/'):
                empty_folders.append(key)
    
    # Delete empty folders
    for folder in empty_folders:
        try:
            s3_client.delete_object(Bucket=bucket_name, Key=folder)
            print(f"Deleted empty folder: {folder} in bucket {bucket_name}")
        except Exception as e:
            print(f"Error deleting folder {folder}: {e}")
    
    # Check if the bucket is empty after deleting folders
    remaining_objects = s3_client.list_objects_v2(Bucket=bucket_name)
    if 'Contents' not in remaining_objects:
        empty_buckets.append(bucket_name)
        print(f"Bucket {bucket_name} is empty.")

# Iterate through all buckets and delete empty folders
for bucket in buckets['Buckets']:
    bucket_name = bucket['Name']
    delete_empty_folders(bucket_name)

# Print empty buckets
if empty_buckets:
    print("\nEmpty buckets found:")
    for empty_bucket in empty_buckets:
        print(empty_bucket)
