Feature: Copy and Timeout

  Scenario: Copy a declaration
    Given a complete draft declaration "D" for agency "STEEL"
    And "D" has a vendor
    And "D" is saved with REMARKS_TXT "original remarks"
    And "D" has been submitted
    When "D" is copied as "C"
    Then the request is accepted
    And "C" field STATUS_CD is "DRFT"
    And "C" field AGENCY_CD is "STEEL"
    And "C" field ENTRY_PORT_CD is "YVR"
    And "C" field DECLARED_VALUE_AMT is "1000"
    And "C" field REMARKS_TXT is "original remarks"
    And "C" field LINE_CNT is "1"
    And "C" field LINE_TOTAL_AMT is "1000"
    And "C" field PARTY_CNT is "2"
    And "C" field SUBMIT_TMSTP is empty
    And "C" is linked to "D"
    And "C" has an activity "COPY" from "-" to "DRFT"

  Scenario: A submitted declaration with no response times out
    Given a complete draft declaration "D" for agency "NONE"
    And "D" has been submitted
    And the timeout is 0 hours
    When the timeout scan runs
    Then "D" field STATUS_CD is "TMOT"
    And "D" has an activity "TIMEOUT" from "SUBM" to "TMOT"
    And the timeout is set back to 4 hours

  Scenario: A timeout before the timeout hours is rejected
    Given a complete draft declaration "D" for agency "NONE"
    And "D" has been submitted
    When "D" requests the timeout action
    Then the request is rejected with "no route"
    And "D" field STATUS_CD is "SUBM"
