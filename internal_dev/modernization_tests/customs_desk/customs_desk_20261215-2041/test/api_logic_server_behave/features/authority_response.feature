Feature: Authority Response

  Scenario: An acknowledgement moves the declaration to Acknowledged
    Given a complete draft declaration "D" for agency "NONE"
    And "D" has been submitted
    When the authority sends "ACK" for "D" at "2026-12-01 10:00:00"
    Then the response message was processed
    And "D" field STATUS_CD is "ACKD"
    And "D" has an activity "RESPONSE" from "SUBM" to "ACKD"

  Scenario: A release moves the declaration to Released and sets the release date
    Given a complete draft declaration "D" for agency "NONE"
    And "D" has been submitted
    When the authority sends "REL" for "D" at "2026-12-01 13:05:00"
    Then the response message was processed
    And "D" field STATUS_CD is "RELS"
    And "D" field RELEASE_DT is "2026-12-01"

  Scenario: A hold moves the declaration to Held
    Given a complete draft declaration "D" for agency "NONE"
    And "D" has been submitted
    When the authority sends "HLD" for "D" at "2026-12-01 11:00:00"
    Then "D" field STATUS_CD is "HELD"

  Scenario: A response that is not allowed is kept and ignored
    Given a complete draft declaration "D" for agency "NONE"
    And "D" has been submitted
    And the authority sends "REL" for "D" at "2026-12-01 13:05:00"
    When the authority sends "ACK" for "D" at "2026-12-01 14:00:00"
    Then the response message was processed
    And "D" field STATUS_CD is "RELS"
    And "D" has 2 authority responses
    And "D" has an activity "RESPONSE" described as "ignored"

  Scenario: The release date is set only by a release
    Given a complete draft declaration "D" for agency "NONE"
    When "D" is saved with RELEASE_DT "2026-12-01"
    Then the request is rejected with "the release date is set only by a release response"

  Scenario: A response for an unknown declaration is recorded with its error (live Kafka only)
    Given a complete draft declaration "D" for agency "NONE"
    When the authority sends "ACK" for an unknown declaration, live
    Then the response message has an error
