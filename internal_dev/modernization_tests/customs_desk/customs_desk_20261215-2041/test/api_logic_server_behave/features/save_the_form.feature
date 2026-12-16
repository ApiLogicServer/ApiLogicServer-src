Feature: Save the Form

  Scenario: A draft declaration is edited
    Given a draft declaration "D" for agency "NONE" with port "YVR" and value 1500
    When "D" is saved with REMARKS_TXT "first remarks"
    Then the request is accepted
    And "D" field REMARKS_TXT is "first remarks"
    And "D" field LAST_UPDT_USER_ID is "SYSTEM"

  Scenario: A submitted declaration cannot be edited
    Given a complete draft declaration "D" for agency "NONE"
    And "D" has been submitted
    When "D" is saved with REMARKS_TXT "too late"
    Then the request is rejected with "cannot be changed in status SUBM"

  Scenario: A line of a submitted declaration cannot be changed
    Given a complete draft declaration "D" for agency "NONE"
    And "D" has been submitted
    When the first line of "D" is changed to quantity 20
    Then the request is rejected with "cannot be changed in status SUBM"

  Scenario: A line of a submitted declaration cannot be deleted
    Given a complete draft declaration "D" for agency "NONE"
    And "D" has been submitted
    When the first line of "D" is deleted
    Then the request is rejected with "cannot be changed in status SUBM"

  Scenario: A party of a submitted declaration cannot be changed
    Given a complete draft declaration "D" for agency "NONE"
    And "D" has been submitted
    When the importer of "D" is changed to email "new@example.com"
    Then the request is rejected with "cannot be changed in status SUBM"

  Scenario: A rejected declaration can be edited again
    Given a complete draft declaration "D" for agency "NONE"
    And "D" has been submitted
    When the authority sends "REJ" for "D" at "2026-12-01 10:00:00"
    And "D" is saved with REMARKS_TXT "fixed after rejection"
    Then the request is accepted
    And "D" field STATUS_CD is "REJD"
    And "D" field REMARKS_TXT is "fixed after rejection"

  Scenario: A blank field keeps the stored value
    Given a draft declaration "D" for agency "FOOD" with port "YVR" and value 1500
    And "D" is saved with REMARKS_TXT "keep me"
    When "D" is saved with blank ENTRY_PORT_CD, AGENCY_CD and REMARKS_TXT and value 0
    Then the request is accepted
    And "D" field ENTRY_PORT_CD is "YVR"
    And "D" field AGENCY_CD is "FOOD"
    And "D" field REMARKS_TXT is "keep me"
    And "D" field DECLARED_VALUE_AMT is "1500"

  Scenario: A filled field replaces the stored value
    Given a draft declaration "D" for agency "NONE" with port "YVR" and value 1500
    When "D" is saved with ENTRY_PORT_CD "YYZ"
    Then the request is accepted
    And "D" field ENTRY_PORT_CD is "YYZ"

  Scenario: Party count follows parties added, deleted and moved
    Given a draft declaration "D" for agency "NONE" with port "YVR" and value 1500
    And a draft declaration "E" for agency "NONE" with port "YVR" and value 100
    And "D" has an importer in "DE" with province "-", postal "-" and email "a@b.example"
    And "D" has a vendor
    Then "D" field PARTY_CNT is "2"
    When the vendor of "D" is moved to "E"
    Then "D" field PARTY_CNT is "1"
    And "E" field PARTY_CNT is "1"
    When the importer of "D" is deleted
    Then "D" field PARTY_CNT is "0"
