Feature: Submit

  Scenario: A complete declaration is submitted and sent
    Given a complete draft declaration "D" for agency "NONE"
    When "D" is submitted
    Then the request is accepted
    And "D" field SUBMIT_TMSTP is set
    And the declare message for "D" was published 1 time

  Scenario: A draft save sends nothing
    Given a complete draft declaration "D" for agency "NONE"
    When "D" is saved with REMARKS_TXT "still a draft"
    Then the declare message for "D" was published 0 times

  Scenario: A later change does not send again
    Given a complete draft declaration "D" for agency "NONE"
    And "D" has been submitted
    When the authority sends "ACK" for "D" at "2026-12-01 10:00:00"
    Then "D" field STATUS_CD is "ACKD"
    And the declare message for "D" was published 1 time

  Scenario: An empty declaration reports every problem at once
    Given an empty draft declaration "D" for agency "FOOD"
    When "D" is submitted
    Then the request is rejected with "required: ENTRY_PORT_CD, DECLARED_VALUE_AMT"
    And the rejection also says "at least one line is required"
    And the rejection also says "an importer party is required"
    And "D" field STATUS_CD is "DRFT"

  Scenario: A declared value of 0 counts as missing
    Given a draft declaration "D" for agency "NONE" with port "YVR" and value 0
    And "D" gets a line of quantity 10 at 100 with HS "8482.10" from "DE"
    And "D" has an importer in "DE" with province "-", postal "-" and email "a@b.example"
    When "D" is submitted
    Then the request is rejected with "required: DECLARED_VALUE_AMT"

  Scenario: An importer in Canada needs a province and a postal code
    Given a draft declaration "D" for agency "NONE" with port "YVR" and value 1000
    And "D" gets a line of quantity 10 at 100 with HS "8482.10" from "DE"
    And "D" has an importer in "CA" with province "BC", postal "-" and email "a@b.example"
    Then "D" field IMPORTER_ADDR_MISSING_CNT is "1"
    When "D" is submitted
    Then the request is rejected with "needs a province and a postal code"
    When the importer of "D" is changed to postal "V6B 1A1"
    Then "D" field IMPORTER_ADDR_MISSING_CNT is "0"
    When "D" is submitted
    Then the request is accepted

  Scenario: FOOD needs line origins and an importer email
    Given a draft declaration "D" for agency "FOOD" with port "YVR" and value 1000
    And "D" gets a line of quantity 10 at 100 with HS "0201.10" from "-"
    And "D" has an importer in "DE" with province "-", postal "-" and email "-"
    Then "D" field LINE_NO_ORIGIN_CNT is "1"
    And "D" field IMPORTER_EMAIL_MISSING_CNT is "1"
    When "D" is submitted
    Then the request is rejected with "FOOD - every line needs an origin country"
    And the rejection also says "FOOD - the importer needs an email"
    When the first line of "D" is changed to origin "AR"
    And the importer of "D" is changed to email "food@example.com"
    Then "D" field LINE_NO_ORIGIN_CNT is "0"
    And "D" field IMPORTER_EMAIL_MISSING_CNT is "0"
    When "D" is submitted
    Then the request is accepted

  Scenario: STEEL needs HS codes and a vendor
    Given a draft declaration "D" for agency "STEEL" with port "YYZ" and value 1000
    And "D" gets a line of quantity 1 at 1000 with HS "-" from "KR"
    And "D" has an importer in "DE" with province "-", postal "-" and email "-"
    Then "D" field LINE_NO_HS_CNT is "1"
    And "D" field VENDOR_CNT is "0"
    When "D" is submitted
    Then the request is rejected with "STEEL - every line needs an HS code"
    And the rejection also says "STEEL - a vendor party is required"
    When the first line of "D" is changed to HS "7208.51"
    And "D" has a vendor
    Then "D" field LINE_NO_HS_CNT is "0"
    And "D" field VENDOR_CNT is "1"
    When "D" is submitted
    Then the request is accepted

  Scenario: Importer count follows the party type
    Given a draft declaration "D" for agency "NONE" with port "YVR" and value 1000
    And "D" has an importer in "DE" with province "-", postal "-" and email "a@b.example"
    Then "D" field IMPORTER_CNT is "1"
    When the importer of "D" is changed to type "EX"
    Then "D" field IMPORTER_CNT is "0"

  Scenario: Vendor count drops when the vendor is deleted
    Given a draft declaration "D" for agency "NONE" with port "YVR" and value 1000
    And "D" has a vendor
    Then "D" field VENDOR_CNT is "1"
    When the vendor of "D" is deleted
    Then "D" field VENDOR_CNT is "0"

  Scenario: Declared value within 10 percent of the line total is accepted
    Given a draft declaration "D" for agency "NONE" with port "YVR" and value 1100
    And "D" gets a line of quantity 10 at 100 with HS "8482.10" from "DE"
    And "D" has an importer in "DE" with province "-", postal "-" and email "a@b.example"
    When "D" is submitted
    Then the request is accepted

  Scenario: Declared value more than 10 percent from the line total is rejected
    Given a draft declaration "D" for agency "NONE" with port "YVR" and value 1110
    And "D" gets a line of quantity 10 at 100 with HS "8482.10" from "DE"
    And "D" has an importer in "DE" with province "-", postal "-" and email "a@b.example"
    When "D" is submitted
    Then the request is rejected with "differs from the line total"

  Scenario: The submit time is set only by Submit
    Given a complete draft declaration "D" for agency "NONE"
    When "D" is saved with SUBMIT_TMSTP "2026-01-01 00:00:00"
    Then the request is rejected with "the submit time is set only by Submit"
