Feature: Declaration Status

  Scenario: A new declaration starts as Draft
    Given a draft declaration "D" for agency "NONE" with port "YVR" and value 1500
    Then "D" field STATUS_CD is "DRFT"
    And "D" field STATUS_DESC is "Draft"
    And "D" has an activity "SAVE" from "-" to "DRFT"

  Scenario: Submit moves Draft to Submitted
    Given a complete draft declaration "D" for agency "NONE"
    When "D" is submitted
    Then the request is accepted
    And "D" field STATUS_CD is "SUBM"
    And "D" field STATUS_DESC is "Submitted"
    And "D" has an activity "SUBMIT" from "DRFT" to "SUBM"

  Scenario: Setting the status directly is rejected
    Given a complete draft declaration "D" for agency "NONE"
    When "D" is saved with STATUS_CD "RELS"
    Then the request is rejected with "cannot change from DRFT to RELS"
    And "D" field STATUS_CD is "DRFT"

  Scenario: An action not allowed in the status is rejected
    Given a complete draft declaration "D" for agency "NONE"
    And "D" has been submitted
    When "D" is submitted
    Then the request is rejected with "action submit is not allowed"

  Scenario: Cancel a draft
    Given a draft declaration "D" for agency "NONE" with port "YVR" and value 1500
    When "D" is cancelled
    Then the request is accepted
    And "D" field STATUS_CD is "CANC"
    And "D" field STATUS_DESC is "Cancelled"
    And "D" has an activity "CANCEL" from "DRFT" to "CANC"

  Scenario: A released declaration is final
    Given a complete draft declaration "D" for agency "NONE"
    And "D" has been submitted
    And the authority sends "REL" for "D" at "2026-12-01 13:05:00"
    When "D" is cancelled
    Then the request is rejected with "action cancel is not allowed"
    And "D" field STATUS_CD is "RELS"
