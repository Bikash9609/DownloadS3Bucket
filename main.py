import boto3
import os
import threading
from dotenv import load_dotenv

load_dotenv()

def download_s3_bucket(bucket_name, download_dir, s3):
    try:
        # List all objects in the bucket
        paginator = s3.get_paginator('list_objects_v2')
        pages = paginator.paginate(Bucket=bucket_name)

        for page in pages:
            if 'Contents' in page:
                for obj in page['Contents']:
                    key = obj['Key']
                    file_path = os.path.join(download_dir, bucket_name, key.lstrip("/"))

                    # Skip downloading if file already exists locally
                    if os.path.exists(file_path):
                        print(f"File {file_path} already exists. Skipping download.")
                        continue

                    # Ensure the directory structure exists
                    os.makedirs(os.path.dirname(file_path), exist_ok=True)

                    # Download the file
                    print(f"Downloading {key} from bucket {bucket_name} to {file_path}")
                    try:
                        s3.download_file(bucket_name, key, file_path)
                    except Exception as e:
                        print(f"Error downloading {key} from bucket {bucket_name}: {e}")
    except Exception as e:
        print(f"Error processing bucket {bucket_name}: {e}")

def validate_and_delete(bucket_name, download_dir, s3):
    print(f"Validating and deleting files from bucket: {bucket_name}")
    try:
        paginator = s3.get_paginator('list_objects_v2')
        pages = paginator.paginate(Bucket=bucket_name)

        for page in pages:
            if 'Contents' in page:
                for obj in page['Contents']:
                    key = obj['Key']
                    local_file_path = os.path.join(download_dir, bucket_name, key.lstrip("/"))

                    if os.path.exists(local_file_path):
                        try:
                            print(f"File {key} exists locally. Deleting from bucket {bucket_name}.")
                            s3.delete_object(Bucket=bucket_name, Key=key)
                        except Exception as e:
                            print(f"Error deleting {key} from bucket {bucket_name}: {e}")
                    else:
                        print(f"File {key} not found locally. Skipping deletion and logging error.")
    except Exception as e:
        print(f"Error validating and deleting files from bucket {bucket_name}: {e}")

if __name__ == "__main__":
    download_dir = "./downloaded_buckets"

    try:
        # Load credentials from environment variables
        aws_access_key = os.getenv('AWS_MB_ACCESS_KEY_ID')
        aws_secret_key = os.getenv('AWS_MB_SECRET_KEY')
        region_name = os.getenv('AWS_REGION', 'us-east-1')

        # Initialize S3 client
        s3 = boto3.client(
            's3',
            aws_access_key_id=aws_access_key,
            aws_secret_access_key=aws_secret_key,
            region_name=region_name
        )

        # List all buckets
        response = s3.list_buckets()
        buckets = response.get('Buckets', [])

        for bucket in buckets:
            bucket_name = bucket['Name']
            print(f"Processing bucket: {bucket_name}")
            try:
                download_s3_bucket(bucket_name, download_dir, s3)

                # Start a separate thread for validation and deletion
                validation_thread = threading.Thread(target=validate_and_delete, args=(bucket_name, download_dir, s3))
                validation_thread.start()
            except Exception as e:
                print(f"Error starting validation thread for bucket {bucket_name}: {e}")
    except Exception as e:
        print(f"Error initializing S3 client or listing buckets: {e}")
