import os
from behave import given, when, then
from pathlib import Path
from PIL import Image, ImageDraw
from selenium.webdriver.common.keys import Keys
import time

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import os
from profile_upload_test.utils.s3_utils import S3Manager
from profile_upload_test.utils.s3_utils import S3Manager

# Initialize the manager once
s3_manager = S3Manager()

def create_test_image(path, size=(100, 100), color='blue', text='Valid', quality=85):
    img = Image.new('RGB', size, color=color)
    draw = ImageDraw.Draw(img)
    draw.text((10, 10), text, fill='white')
    img.save(path, "JPEG", quality=quality)


def create_large_image(path, min_size_bytes=5 * 1024 * 1024):
    img = Image.new('RGB', (3000, 3000), color='red')
    draw = ImageDraw.Draw(img)
    draw.text((100, 100), "Oversized", fill='white')
    img.save(path, "JPEG", quality=95)
    while os.path.getsize(path) < min_size_bytes:
        img = img.resize((img.size[0] + 500, img.size[1] + 500))
        img.save(path, "JPEG", quality=95)


@given('I am on the home page')
def step_impl(context):
    context.profile_page.navigate_to_home()


@when('I sign up and log in as "{username}" with password "{password}"')
def step_impl(context, username, password):
    context.profile_page.sign_up(username, password)
    alert = context.driver.switch_to.alert
    assert 'success' in alert.text.lower()
    alert.accept()

    context.profile_page.login(username, password)
    assert context.profile_page.is_logged_in(username)


@then('I should see a profile welcome message')
def step_impl(context):
    msg = context.profile_page.get_welcome_message()
    assert "welcome" in msg.lower()


@when('I upload a profile picture larger than 5MB')
def step_impl(context):
    path = os.path.join("test_data", "oversized.jpg")
    os.makedirs("test_data", exist_ok=True)
    if not os.path.exists(path) or os.path.getsize(path) < 5 * 1024 * 1024:
        create_large_image(path)
    context.profile_page.upload_profile_picture(path)


@then('I should see a file size error message')
def step_impl(context):
    msg = context.profile_page.get_error_message().lower()
    assert any(word in msg for word in ["size", "large", "limit", "exceed", "too big"])


@when('I upload a valid profile picture')
def step_impl(context):
    # Create a test image
    test_image_path = os.path.join(os.getcwd(), 'test_data', 'test_profile.jpg')
    os.makedirs(os.path.dirname(test_image_path), exist_ok=True)
    
    # Create a small test image (100x100 pixels)
    from PIL import Image, ImageDraw
    img = Image.new('RGB', (100, 100), color='blue')
    draw = ImageDraw.Draw(img)
    draw.text((10, 10), "Test", fill='white')
    img.save(test_image_path, "JPEG")
    
    # Store the path for cleanup
    context.test_files = getattr(context, 'test_files', [])
    context.test_files.append(test_image_path)
    
    # Upload the image
    success, message = context.profile_page.upload_profile_picture(test_image_path)
    context.upload_success = success
    context.upload_message = message


@then('the upload should be successful')
def step_impl(context):
    assert context.upload_success, f"Upload failed: {context.upload_message}"
    assert context.profile_page.is_upload_successful(), "Upload success message not displayed"


@then('the file should be available in S3')
def step_impl(context):
    # This step will only work if S3 is configured
    if not hasattr(context, 'test_files') or not context.test_files:
        return  # Skip if no test files were created
    
    # Get the last uploaded file
    test_file = context.test_files[-1]
    file_name = os.path.basename(test_file)
    
    # Check if S3 is configured
    if hasattr(context.profile_page, 's3_manager') and context.profile_page.s3_manager:
        assert context.profile_page.s3_manager.file_exists(file_name), \
            f"File {file_name} not found in S3 bucket"
        print(f"File {file_name} verified in S3 bucket")
    else:
        print("S3 not configured, skipping S3 verification")
        context.scenario.skip("S3 not configured")


@when('I sign up with username "{username}" and password "{password}"')
def step_impl(context, username, password):
    try:
        print(f"Starting signup process for user: {username}")
        
        # Store credentials for later use
        context.username = username
        context.password = password
        
        print("Clearing existing user data...")
        context.profile_page.driver.execute_script("window.localStorage.clear();")
        
        print("Navigating to home page...")
        context.profile_page.navigate_to_home()
        time.sleep(2)
        
        print("Filling signup form...")
        username_field = context.profile_page.driver.find_element(*context.profile_page.locators.SIGNUP_USERNAME)
        password_field = context.profile_page.driver.find_element(*context.profile_page.locators.SIGNUP_PASSWORD)
        
        username_field.clear()
        username_field.send_keys(username)
        password_field.clear()
        password_field.send_keys(password)
        
        print("Submitting signup form...")
        signup_button = context.profile_page.driver.find_element(*context.profile_page.locators.SIGNUP_BUTTON)
        signup_button.click()
        
        try:
            WebDriverWait(context.profile_page.driver, 5).until(EC.alert_is_present())
            alert = context.profile_page.driver.switch_to.alert
            alert_text = alert.text
            print(f"Signup alert: {alert_text}")
            alert.accept()
            
            # Verify successful signup
            if 'success' in alert_text.lower():
                print(f"\n✅ SIGNUP SUCCESS: {alert_text}\n")
            else:
                print(f"\n SIGNUP FAILED: {alert_text}\n")
                raise Exception(f"Signup failed: {alert_text}")
                
            time.sleep(1)  # Wait for any redirects
            
        except TimeoutException:
            print("No alert appeared after signup - checking if we're already on login page")
            # Check if we're on the login page
            if "login" not in context.profile_page.driver.current_url.lower():
                print("Not on login page after signup - attempting to navigate to login")
                context.profile_page.navigate_to_login()
                time.sleep(1)
        
    except Exception as e:
        print(f"Error during signup: {str(e)}")
        if hasattr(context.profile_page.driver, 'save_screenshot'):
            context.profile_page.driver.save_screenshot('signup_error.png')
            print("Screenshot saved as signup_error.png")
        raise


@when('I log in with username "{username}" and password "{password}"')
def step_impl(context, username, password):
    try:
        print(f"Starting login process for user: {username}")
        
        username = getattr(context, 'username', username)
        password = getattr(context, 'password', password)
        
        current_url = context.profile_page.driver.current_url.lower()
        if "login" not in current_url:
            print("Navigating to login page...")
            context.profile_page.navigate_to_login()
            time.sleep(1)  # Wait for the page to load
        

        try:
            WebDriverWait(context.profile_page.driver, 2).until(EC.alert_is_present())
            alert = context.profile_page.driver.switch_to.alert
            alert_text = alert.text
            print(f"Dismissing existing alert: {alert_text}")
            alert.accept()
        except (TimeoutException, Exception) as e:
            pass
        

        print("Filling login form...")
        username_field = context.profile_page.driver.find_element(*context.profile_page.locators.LOGIN_USERNAME)
        password_field = context.profile_page.driver.find_element(*context.profile_page.locators.LOGIN_PASSWORD)
        
        # Clear fields and enter credentials
        username_field.clear()
        username_field.send_keys(username)
        password_field.clear()
        password_field.send_keys(password)
        
        # Submit the form
        print("Submitting login form...")
        login_button = context.profile_page.driver.find_element(*context.profile_page.locators.LOGIN_BUTTON)
        login_button.click()
        
        # Handle any alerts after login attempt
        try:
            WebDriverWait(context.profile_page.driver, 5).until(EC.alert_is_present())
            alert = context.profile_page.driver.switch_to.alert
            alert_text = alert.text
            print(f"Login alert: {alert_text}")
            alert.accept()
            
            # Check for error messages
            if 'error' in alert_text.lower() or 'invalid' in alert_text.lower():
                print(f"\n LOGIN FAILED: {alert_text}\n")
                raise Exception(f"Login failed: {alert_text}")
            else:
                print(f"\n✅ LOGIN SUCCESS: {alert_text}\n")
                
        except TimeoutException:
            print("No alert appeared after login - assuming successful login")
        
        time.sleep(1)
        print(f"Current URL after login: {context.profile_page.driver.current_url}")
        
        if "profile" not in context.profile_page.driver.current_url.lower():
            print("Warning: Not on profile page after login")
        
    except Exception as e:
        print(f"Error during login: {str(e)}")
        if hasattr(context.profile_page.driver, 'save_screenshot'):
            context.profile_page.driver.save_screenshot('login_error.png')
            print("Screenshot saved as login_error.png")
        raise


@then('I should be logged in as "{username}"')
def step_impl(context, username):
    assert context.profile_page.is_logged_in(username), f"User {username} is not logged in"


@when('I upload an oversized profile picture')
def step_impl(context):
    try:
        path = os.path.join("test_data", "oversized.jpg")
        os.makedirs("test_data", exist_ok=True)
        
        print(f"\n=== UPLOADING OVERSIZED IMAGE ===")
        print(f"Image path: {path}")
        
        # Create the image if it doesn't exist or is too small
        if not os.path.exists(path) or os.path.getsize(path) < 5 * 1024 * 1024:
            print("Creating oversized test image...")
            create_large_image(path)
        
        file_size = os.path.getsize(path) / (1024 * 1024)  # Size in MB
        print(f"File size: {file_size:.2f} MB")
        
        # Perform the upload
        print("Initiating file upload...")
        context.profile_page.upload_profile_picture(path)
        print("File upload completed")
        
    except Exception as e:
        print(f"\n ERROR DURING UPLOAD: {str(e)}")
        if hasattr(context.profile_page.driver, 'save_screenshot'):
            context.profile_page.driver.save_screenshot('upload_error.png')
            print("Screenshot saved as upload_error.png")
        raise


@then('I should see an error message about file size limit')
def step_impl(context):
    try:
        msg = context.profile_page.get_error_message()
        print(f"\n=== ERROR MESSAGE ===\n{msg}\n===================\n")
        assert any(word in msg.lower() for word in ["size", "large", "limit", "exceed", "too big"]), \
            f"Expected file size error message, but got: {msg}"
        print("✓ Verified error message about file size limit")
    except Exception as e:
        print(f"\n Error verifying error message: {str(e)}")
        raise


@then('I should see the upload success message')
def step_impl(context):
    msg = context.profile_page.get_success_message().lower()
    assert any(word in msg for word in ["success", "uploaded", "saved"]), \
        f"Expected success message, but got: {msg}"


@when('I log out')
def step_impl(context):
    context.profile_page.logout()


@then('I should be redirected to the login page')
def step_impl(context):
    assert context.profile_page.on_login_page(), "Not redirected to login page"


def after_scenario(context, scenario):
    if hasattr(context, 'test_files') and context.test_files:
        # Clean up test files
        for file_path in context.test_files:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception as e:
                print(f"Error cleaning up file {file_path}: {e}")
        
        # Clean up S3 files if configured
        if hasattr(context, 'profile_page') and hasattr(context.profile_page, 's3_manager') and context.profile_page.s3_manager:
            for file_path in context.test_files:
                file_name = os.path.basename(file_path)
                try:
                    if context.profile_page.s3_manager.file_exists(file_name):
                        context.profile_page.s3_manager.delete_file(file_name)
                        print(f"Cleaned up S3 file: {file_name}")
                except Exception as e:
                    print(f"Error cleaning up S3 file {file_name}: {e}")


@given('I am logged in as "{username}" with password "{password}"')
def step_impl(context, username, password):
    context.username = username
    context.password = password

    print(f"Logging in as existing user: {username}")

    context.profile_page.navigate_to_home()
    time.sleep(1)

    context.profile_page.navigate_to_login()
    time.sleep(1)

    context.profile_page.login(username, password)

    assert context.profile_page.is_logged_in(username), f"Login failed for {username}"
    print("✓ User is successfully logged in")


@when("I upload a valid profile picture directly to S3")
def step_impl(context):
    from profile_upload_test.utils.s3_utils import S3Manager

    s3 = S3Manager()
    file_path = "profile_upload_test/data/test_profile.jpg"
    success, message = s3.upload_file(file_path)

    context.upload_success = success
    context.upload_message = message

    if success:
        print(f"✅ Uploaded to S3: {message}")
    else:
        print(f"❌ Upload failed: {message}")
