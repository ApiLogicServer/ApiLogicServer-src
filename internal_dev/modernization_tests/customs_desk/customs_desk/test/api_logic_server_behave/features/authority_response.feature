Feature: Authority Response

  Scenario: Acknowledge message is delivered
    Given a submitted declaration
    When an authority response "ACK" message for the declaration is delivered to topic authority_response_in
    Then the message was stored
    And the declaration status is "ACKD" with description "Acknowledged"

  Scenario: Release sets the release date
    Given a submitted declaration
    When the authority responds "REL" at "2026-12-01 13:05:00"
    Then the declaration status is "RELS" with description "Released"
    And the release date is "2026-12-01"

  Scenario: Hold then release
    Given a submitted declaration
    When the authority responds "HLD"
    Then the declaration status is "HELD" with description "Held for Inspection"
    When the authority responds "REL"
    Then the declaration status is "RELS" with description "Released"

  Scenario: Reject returns the declaration to the broker
    Given a submitted declaration
    When the authority responds "REJ"
    Then the declaration status is "REJD" with description "Rejected"

  Scenario: Response that does not apply is kept and ignored
    Given a complete draft "NONE" declaration
    When the authority responds "ACK"
    Then the response is stored
    And the declaration status is "DRFT" with description "Draft"
    And the last activity is "IGNORED" from "DRFT" to "DRFT" with user and time

  Scenario: Response for an unknown declaration is recorded on the message (live Kafka only)
    Given a complete draft "NONE" declaration
    When an authority response message for an unknown declaration is delivered live
    Then the message has error_text
