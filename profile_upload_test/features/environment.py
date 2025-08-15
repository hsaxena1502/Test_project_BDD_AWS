# features/environment.py

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from profile_upload_test.pages.profile_page import ProfilePage
from profile_upload_test.utils.s3_utils import S3Manager  # ⬅️ import your S3 class
import os

def before_all(context):
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    service = Service(executable_path="/usr/local/bin/chromedriver")
    context.driver = webdriver.Chrome(service=service, options=chrome_options)

    # ✅ initialize the page object here
    context.profile_page = ProfilePage(context.driver)

def after_all(context):
    if hasattr(context, 'driver'):
        context.driver.quit()

    # 📤 Upload test report to S3
    report_path = os.path.join(os.getcwd(), "reports", "report.html")  # adjust as needed
    bucket_name = "cascade-profile-uploads"
    object_name = "test-reports/report.html"  # you can also make this timestamped

    if os.path.exists(report_path):
        s3 = S3Manager(bucket_name)
        success, message = s3.upload_file(report_path, object_name)
        print("✅ Report uploaded:", success)
        print("📂 S3 Path:", message)

        # (Optional) get pre-signed URL
        url = s3.get_file_url(object_name)
        print("🔗 Access report at:", url)
    else:
        print("⚠️ Report not found:", report_path)
