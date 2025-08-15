import os
import sys
import time
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from profile_upload_test.locators.profile_locators import ProfilePageLocators
from profile_upload_test.config import BASE_URL


# Add the project root to the path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.append(project_root)




class ProfilePage:
    """Page Object for the QA Lead Assignment profile page"""

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
        self.locators = ProfilePageLocators()

    def navigate_to_home(self):
        """Navigate to the home page"""
        self.driver.get(BASE_URL)
        self.wait.until(
            EC.presence_of_element_located(self.locators.SIGNUP_USERNAME)
        )

    def sign_up(self, username, password):
        """Sign up with the given username and password"""
        self.driver.find_element(*self.locators.SIGNUP_USERNAME).send_keys(username)
        self.driver.find_element(*self.locators.SIGNUP_PASSWORD).send_keys(password)
        self.driver.find_element(*self.locators.SIGNUP_BUTTON).click()
        time.sleep(1)  # Replace with alert wait if needed

    def login(self, username, password):
        """Log in with the given username and password"""
        self.driver.find_element(*self.locators.LOGIN_USERNAME).send_keys(username)
        self.driver.find_element(*self.locators.LOGIN_PASSWORD).send_keys(password)
        self.driver.find_element(*self.locators.LOGIN_BUTTON).click()
        time.sleep(1)  # Replace with element wait if needed

    def is_logged_in(self, username):
        try:
            print("Checking if user is logged in...")
            print(f"Current URL: {self.driver.current_url}")
            print(f"Page title: {self.driver.title}")

            try:
                welcome_element = self.wait.until(
                    EC.visibility_of_element_located(self.locators.WELCOME_MSG)
                )
                welcome_text = welcome_element.text
                print(f"Found welcome message: {welcome_text}")
                return username.lower() in welcome_text.lower()
            except Exception as e:
                print(f"Could not find welcome message: {str(e)}")

            # Check for any error messages
            try:
                error_elements = self.driver.find_elements(By.CSS_SELECTOR, ".error, .alert-danger, .error-message")
                for elem in error_elements:
                    if elem.is_displayed():
                        print(f"Error message found: {elem.text}")
            except:
                pass

            if "login" in self.driver.current_url.lower():
                print("Still on login page after login attempt")

            return False

        except Exception as e:
            print(f"Error in is_logged_in: {str(e)}")
            return False

    def upload_profile_picture(self, file_path):
        abs_file_path = os.path.abspath(file_path)

        try:
            file_input = self.wait.until(
                EC.presence_of_element_located(self.locators.PROFILE_PIC_INPUT)
            )
            file_input.send_keys(abs_file_path)

            try:
                upload_button = self.wait.until(
                    EC.element_to_be_clickable(self.locators.UPLOAD_BUTTON)
                )
                upload_button.click()
            except Exception:
                pass  # If no upload button, assume auto-submit

            # Wait and return success message if exists
            success_text = self.get_success_message()
            return True, success_text

        except Exception as e:
            print(f"Upload failed: {e}")
            try:
                error_text = self.get_error_message()
            except:
                error_text = str(e)
            return False, error_text

    def get_success_message(self):

        return self.wait.until(
            EC.visibility_of_element_located(self.locators.UPLOAD_SUCCESS_MSG)
        ).text

    def get_error_message(self):

        return self.wait.until(
            EC.visibility_of_element_located(self.locators.UPLOAD_ERROR_MSG)
        ).text

    def navigate_to_login(self):
        """Navigate to the login section"""
        self.driver.get(f"{BASE_URL}#login")
        time.sleep(1)  # Wait for page to load
        
    def enter_login_username(self, username):
        self.driver.find_element(*self.locators.LOGIN_USERNAME).send_keys(username)
        
    def enter_login_password(self, password):
        self.driver.find_element(*self.locators.LOGIN_PASSWORD).send_keys(password)
        
    def submit_login(self):
        self.driver.find_element(*self.locators.LOGIN_BUTTON).click()
        time.sleep(1)  # Wait for login to complete
        
    def logout(self):
        self.driver.find_element(*self.locators.LOGOUT_BUTTON).click()
        time.sleep(1)  # Wait for logout to complete
        
    def on_login_page(self):
        return "login" in self.driver.current_url.lower() or "#login" in self.driver.current_url.lower()
        
    def on_home_page(self):
        return self.driver.current_url.rstrip("/") == BASE_URL.rstrip("/") or "#" not in self.driver.current_url

    def is_upload_successful(self):
        try:
            message = self.get_success_message()
            print(f"Success message displayed: {message}")
            return "uploaded" in message.lower()
        except Exception as e:
            print(f"Upload not successful: {str(e)}")
            return False
