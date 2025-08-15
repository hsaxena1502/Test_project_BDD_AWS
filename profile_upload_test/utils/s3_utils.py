import boto3
import os
from pathlib import Path
from typing import Optional, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class S3Manager:
    """A class to handle S3 operations for the test framework"""

    def __init__(self, bucket_name="harshcascadeprojecttest", region_name="ap-south-1"):

        self.bucket_name = bucket_name
        self.region = region_name
        self.s3_client = boto3.client('s3', region_name=region_name)

    def upload_file(self, file_path: str, object_name: Optional[str] = None) -> Tuple[bool, str]:
        """
        Upload a file to the S3 bucket

        Args:
            file_path (str): Path to the file to upload
            object_name (str, optional): S3 object name. If not specified, file name is used

        Returns:
            tuple: (success: bool, message: str)
        """
        try:
            if not os.path.exists(file_path):
                return False, f"File not found: {file_path}"

            if object_name is None:
                object_name = os.path.basename(file_path)

            self.s3_client.upload_file(file_path, self.bucket_name, object_name)
            logger.info(f"Successfully uploaded {file_path} to {self.bucket_name}/{object_name}")
            return True, f"s3://{self.bucket_name}/{object_name}"

        except Exception as e:
            error_msg = f"Error uploading file to S3: {str(e)}"
            logger.error(error_msg)
            return False, error_msg

    def file_exists(self, object_name: str) -> bool:
        """Check if a file exists in the S3 bucket"""
        try:
            self.s3_client.head_object(Bucket=self.bucket_name, Key=object_name)
            return True
        except:
            return False

    def delete_file(self, object_name: str) -> bool:
        """Delete a file from the S3 bucket"""
        try:
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=object_name)
            logger.info(f"Successfully deleted {object_name} from {self.bucket_name}")
            return True
        except Exception as e:
            logger.error(f"Error deleting file from S3: {str(e)}")
            return False

    def get_file_url(self, object_name: str, expiration: int = 3600) -> str:
        """
        Generate a pre-signed URL for an S3 object

        Args:
            object_name (str): Name of the S3 object
            expiration (int): Expiration time in seconds

        Returns:
            str: Pre-signed URL or empty string on error
        """
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket_name, 'Key': object_name},
                ExpiresIn=expiration
            )
            return url
        except Exception as e:
            logger.error(f"Error generating pre-signed URL: {str(e)}")
            return ""
