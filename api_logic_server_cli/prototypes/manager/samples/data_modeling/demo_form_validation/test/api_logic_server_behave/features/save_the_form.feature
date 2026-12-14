Feature: Save the Form

  Scenario: Blank fields keep the stored values
    Given a new declaration at "YVR" with remarks "fragile" and declared value 1500
    When the form is saved with a blank entry location and remarks, and declared value 0
    Then the request succeeds
    And the declaration entry_location is "YVR"
    And the declaration remarks is "fragile"
    And the declaration declared_value is 1500

  Scenario: Entered fields replace the stored values
    Given a new declaration at "YVR" with remarks "fragile" and declared value 1500
    When the form is saved with entry location "YYZ", remarks "handle with care" and declared value 900
    Then the request succeeds
    And the declaration entry_location is "YYZ"
    And the declaration declared_value is 900
