"""Configuration settings for the test framework."""
import os
from urllib.parse import urljoin
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

# Base URL configuration
DEFAULT_LOCAL_URL = 'file:///Users/cdp/Downloads/QA%20Lead%20Take%20Home%20Assignment/qa-lead-assignment-homepage.html'
BASE_URL = os.getenv('BASE_URL', DEFAULT_LOCAL_URL)
PROFILE_PAGE_URL = urljoin(BASE_URL, 'profile')

# AWS S3 Configuration
AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')
AWS_REGION = os.getenv('AWS_REGION', 'ap-south-1')  # Default to Mumbai region
S3_BUCKET_NAME = os.getenv('S3_BUCKET_NAME')

# Configure boto3 with credentials if they exist
if AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY:
    import boto3
    boto3.setup_default_session(
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
        region_name=AWS_REGION
    )

# Define what gets imported with 'from config import *'
__all__ = [
    'BASE_URL', 
    'PROFILE_PAGE_URL',
    'AWS_ACCESS_KEY_ID',
    'AWS_SECRET_ACCESS_KEY',
    'AWS_REGION',
    'S3_BUCKET_NAME'
]
