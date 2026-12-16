Feature: Copy and Timeout

  Scenario: Copy a submitted declaration
    Given a submitted declaration
    When the declaration is copied as a new shipment
    Then the request succeeds
    And the copy is a draft linked to the original with its agency, port, declared value and remarks
    And the copy has 2 lines totalling 1500 and 2 parties
    And the copy has no submit time
    And the copy's last activity is "COPY"

  Scenario: Editing the copy leaves the original unchanged
    Given a complete draft "NONE" declaration
    When the declaration is copied as a new shipment
    And the copy's first line quantity is changed to 20
    Then the copy has 2 lines totalling 2500 and 2 parties
    And the declaration line count is 2 and line total is 1500

  Scenario: Unanswered submission times out
    Given a submitted declaration
    When the declaration was submitted 5 hours ago and the timeout scan runs
    Then the declaration status is "TMOT" with description "Timed Out"
    And the last activity is "TIMEOUT" from "SUBM" to "TMOT" with user and time

  Scenario: Recent submission does not time out
    Given a submitted declaration
    When the timeout scan runs
    Then the declaration status is "SUBM" with description "Submitted"

  Scenario: Timed out declaration is resubmitted
    Given a submitted declaration
    When the declaration was submitted 5 hours ago and the timeout scan runs
    And the declaration is submitted
    Then the declaration status is "SUBM" with description "Submitted"
