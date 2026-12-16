Feature: Save the Form

  Scenario: Draft declaration is edited and stamped
    Given a complete draft "NONE" declaration
    When the declaration remarks are changed to "urgent"
    Then the request succeeds
    And the declaration was stamped with the user and time
    And the last activity is "SAVE" from "DRFT" to "DRFT" with user and time

  Scenario: Submitted declaration cannot be changed
    Given a submitted declaration
    When the declaration remarks are changed to "too late"
    Then the request is rejected with "cannot be changed in status SUBM"

  Scenario: Line of a submitted declaration cannot be changed
    Given a submitted declaration
    When the first line unit value is changed to 120
    Then the request is rejected with "cannot be changed in status SUBM"

  Scenario: Line cannot be added to a submitted declaration
    Given a submitted declaration
    When a line with quantity 1 and unit value 5 is added
    Then the request is rejected with "cannot be changed in status SUBM"

  Scenario: Party of a submitted declaration cannot be changed
    Given a submitted declaration
    When the importer's email is cleared
    Then the request is rejected with "cannot be changed in status SUBM"

  Scenario: Party cannot be added to a submitted declaration
    Given a submitted declaration
    When an exporter party is added
    Then the request is rejected with "cannot be changed in status SUBM"

  Scenario: Rejected declaration can be edited again
    Given a submitted declaration
    When the authority responds "REJ"
    And the declaration remarks are changed to "corrected"
    Then the request succeeds
    And the declaration status is "REJD" with description "Rejected"

  Scenario: Blank fields keep the stored values
    Given a complete draft "NONE" declaration
    When the declaration is saved with a blank entry port and remarks
    And the declared value is saved as 0
    Then the declaration entry port is "YVR", remarks "first remarks" and declared value 1500
