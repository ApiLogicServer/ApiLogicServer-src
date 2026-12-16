Feature: Declaration Status

  Scenario: New declaration starts in Draft
    Given a complete draft "NONE" declaration
    Then the declaration status is "DRFT" with description "Draft"
    And the last activity is "SAVE" from no status to "DRFT" with user and time

  Scenario: Submit changes the status and its description
    Given a complete draft "NONE" declaration
    When the declaration is submitted
    Then the request succeeds
    And the declaration status is "SUBM" with description "Submitted"
    And the last activity is "SUBMIT" from "DRFT" to "SUBM" with user and time

  Scenario: Action not allowed in the status is rejected
    Given a complete draft "NONE" declaration
    When the declaration action "release" is requested
    Then the request is rejected with "Cannot move declaration"
    And the declaration status is "DRFT" with description "Draft"

  Scenario: Direct status change is rejected
    Given a complete draft "NONE" declaration
    When the status is set directly to "RELS"
    Then the request is rejected with "Cannot move declaration"

  Scenario: Unknown status code is rejected
    Given a complete draft "NONE" declaration
    When the status is set directly to "ZZZZ"
    Then the request is rejected
    And the declaration status is "DRFT" with description "Draft"

  Scenario: Cancelled declaration is final
    Given a complete draft "NONE" declaration
    When the declaration action "cancel" is requested
    And the declaration is submitted
    Then the request is rejected with "Cannot move declaration"
    And the declaration status is "CANC" with description "Cancelled"

  Scenario: Response records an activity
    Given a submitted declaration
    When the authority responds "ACK"
    Then the declaration status is "ACKD" with description "Acknowledged"
    And the last activity is "RESPONSE" from "SUBM" to "ACKD" with user and time
