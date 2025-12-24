# DownloadS3Bucket

A Python tool to download all files from AWS S3 buckets and optionally delete them from the bucket after successful local download.

## Features

- Downloads all files from all S3 buckets in your AWS account
- Skips files that already exist locally
- Validates and deletes files from S3 after successful local download (runs in a separate thread)
- Deletes empty folders from S3 buckets

## Prerequisites

- Python 3.10+
- AWS account with S3 access
- AWS credentials (Access Key ID and Secret Access Key)

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd DownloadS3Bucket
```

2. Create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install boto3 python-dotenv
```

## Configuration

Create a `.env` file in the root directory with your AWS credentials:

```env
AWS_MB_ACCESS_KEY_ID=your_access_key_id
AWS_MB_SECRET_KEY=your_secret_access_key
AWS_REGION=us-east-1
```

**Important**: The `.env` file is already in `.gitignore` and will not be committed to the repository.

## Usage

### Download and Delete from S3

Run the main script to download all files from all buckets and delete them after successful download:

```bash
python main.py
```

Files will be downloaded to `./downloaded_buckets/` directory, organized by bucket name.

### Delete Empty Folders

Run the delete script to remove empty folders from all S3 buckets:

```bash
python delete.py
```

## How It Works

1. **main.py**: 
   - Lists all S3 buckets in your AWS account
   - Downloads all files from each bucket to local storage
   - Runs validation and deletion in a separate thread for each bucket
   - Only deletes files from S3 if they exist locally

2. **delete.py**:
   - Lists all S3 buckets
   - Identifies and deletes empty folders (objects ending with `/`)
   - Reports which buckets are empty after cleanup

## Security

- All AWS credentials are loaded from environment variables
- No secrets are hardcoded in the source code
- The `.env` file is excluded from version control

