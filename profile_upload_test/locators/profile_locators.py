from selenium.webdriver.common.by import By

class ProfilePageLocators:
    SIGNUP_USERNAME = (By.XPATH, "//*[@id='signup-username']")
    SIGNUP_PASSWORD = (By.XPATH, "//*[@id='signup-password']")
    SIGNUP_BUTTON = (By.XPATH, "//button[contains(@onclick, 'signup')]")
    Ok_button= (By.XPATH, "//button[contains(@onclick, 'ok')]")
    
    LOGIN_USERNAME = (By.XPATH, "//*[@id='login-username']")
    LOGIN_PASSWORD = (By.XPATH, "//*[@id='login-password']")
    LOGIN_BUTTON = (By.XPATH, "//*[@id='login']/button")
    
    # Profile Section
    WELCOME_MSG = (By.XPATH, "//*[@id='welcome-msg']")
    PROFILE_PIC_INPUT = (By.XPATH, "//*[@id='profile-pic']")
    UPLOAD_BUTTON = (By.XPATH, "//button[contains(@onclick, 'uploadProfilePic')]")
    UPLOAD_SUCCESS_MSG = (By.XPATH, "//*[@id='upload-msg']")
    UPLOAD_ERROR_MSG = (By.XPATH, "//*[@id='upload-msg']")
    LOGOUT_BUTTON = (By.XPATH, "//button[contains(@onclick, 'logout')]")
