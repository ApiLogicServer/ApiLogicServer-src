Feature: Cancel

  Scenario: Cancelling a sent declaration sends a cancel message
    Given a complete draft declaration "D" for agency "NONE"
    And "D" has been submitted
    When "D" is cancelled
    Then the request is accepted
    And "D" field STATUS_CD is "CANC"
    And the cancel message for "D" was published 1 time

  Scenario: Cancelling a draft sends nothing
    Given a complete draft declaration "D" for agency "NONE"
    When "D" is cancelled
    Then the request is accepted
    And the cancel message for "D" was published 0 times
