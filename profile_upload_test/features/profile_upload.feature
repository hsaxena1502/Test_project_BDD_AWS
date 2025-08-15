Feature: User Profile Upload Validation
  As a user,
  I want to log in and upload a profile picture,
  So that I can personalize my account.

  @upload
  Scenario: Validate profile picture uploads with size restrictions
    Given I am on the home page
    
    # Sign up
    When I sign up with username "testuser" and password "Test@123"
    
    # Log in
    And I log in with username "testuser" and password "Test@123"
    Then I should be logged in as "testuser"
    
    # Test profile picture
    When I upload an oversized profile picture
    Then I should see an error message about file size limit

    When I upload a valid profile picture
    Then I should see the upload success message

    # Clean
    When I log out
    Then I should be redirected to the login page

  @s3_upload
  Scenario: Upload profile picture to S3
    Given I am logged in as "testuser" with password "Test@123"
    When I upload a valid profile picture directly to S3
    Then the upload should be successful
    And the file should be available in S3
