Feature: Cancel

  Scenario: Cancel a draft sends nothing
    Given a complete draft "NONE" declaration
    When the declaration action "cancel" is requested
    Then the request succeeds
    And the declaration status is "CANC" with description "Cancelled"
    And no "cancel_out" message was published for the declaration
    And the last activity is "CANCEL" from "DRFT" to "CANC" with user and time

  Scenario: Cancel a submitted declaration sends a cancel
    Given a submitted declaration
    When the declaration action "cancel" is requested
    Then the declaration status is "CANC" with description "Cancelled"
    And exactly 1 "cancel_out" message was published for the declaration

  Scenario: Cancel a held declaration sends a cancel
    Given a submitted declaration
    When the authority responds "HLD"
    And the declaration action "cancel" is requested
    Then exactly 1 "cancel_out" message was published for the declaration

  Scenario: Cancel a released declaration is rejected
    Given a submitted declaration
    When the authority responds "REL"
    And the declaration action "cancel" is requested
    Then the request is rejected with "Cannot move declaration"
    And no "cancel_out" message was published for the declaration
