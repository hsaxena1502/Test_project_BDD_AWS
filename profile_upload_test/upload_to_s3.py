import boto3
import os

bucket_name = 'harshcascadeprojecttest'
local_file_path = 'sample/test_log.txt'  # This is your dummy file
s3_file_key = os.path.basename(local_file_path)

def upload_file_to_s3(local_path, bucket, key):
    s3 = boto3.client('s3')
    try:
        s3.upload_file(local_path, bucket, key)
        print(f"✅ Uploaded '{local_path}' to bucket '{bucket}' as '{key}'")
    except Exception as e:
        print(f"❌ Upload failed: {str(e)}")

upload_file_to_s3(local_file_path, bucket_name, s3_file_key)

