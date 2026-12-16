Feature: Submit

  Scenario: Complete declaration is submitted
    Given a complete draft "NONE" declaration
    When the declaration is submitted
    Then the request succeeds
    And the declaration status is "SUBM" with description "Submitted"
    And the submit time is set
    And a "declare_out" message was published for the declaration

  Scenario: Draft save does not send or stamp
    Given a complete draft "NONE" declaration
    When the declaration remarks are changed to "still drafting"
    Then the submit time is not set
    And no "declare_out" message was published for the declaration

  Scenario: Response to a submitted declaration does not send it again
    Given a submitted declaration
    When the authority responds "ACK"
    Then exactly 1 "declare_out" message was published for the declaration

  Scenario: Empty declaration reports every problem at once
    Given an empty draft "FOOD" declaration
    When the declaration is submitted
    Then the request is rejected with "ENTRY_PORT_CD, DECLARED_VALUE_AMT"
    And the rejection also says "at least one line is required"
    And the rejection also says "an importer party is required"
    And the declaration status is "DRFT" with description "Draft"

  Scenario: Declared value of 0 counts as missing
    Given a complete draft "NONE" declaration
    When the declared value is changed to 0 directly
    And the declaration is submitted
    Then the request is rejected with "DECLARED_VALUE_AMT"

  Scenario: Canadian importer needs province and postal code
    Given a complete draft "NONE" declaration
    When the importer's province and postal code are cleared
    And the declaration is submitted
    Then the request is rejected with "PROV_CD, POSTAL_CD"

  Scenario: Importer type change leaves the importer count
    Given a complete draft "NONE" declaration
    When the importer's party type is changed to "EX"
    Then the declaration importer count is 0 and vendor count is 1
    When the declaration is submitted
    Then the request is rejected with "an importer party is required"

  Scenario: Food declaration needs origin countries and importer email
    Given a complete draft "FOOD" declaration
    When the first line's origin country is cleared
    And the importer's email is cleared
    And the declaration is submitted
    Then the request is rejected with "ORIGIN_CTRY_CD"
    And the rejection also says "EMAIL_ADDR"

  Scenario: Food rules do not apply to other agencies
    Given a complete draft "NONE" declaration
    When the first line's origin country is cleared
    And the declaration is submitted
    Then the request succeeds

  Scenario: Steel declaration needs HS codes and a vendor
    Given a complete draft "STEEL" declaration
    When the first line's HS code is cleared
    And the vendor party is deleted
    Then the declaration importer count is 1 and vendor count is 0
    When the declaration is submitted
    Then the request is rejected with "HS_CD"
    And the rejection also says "needs a vendor party"

  Scenario: Steel declaration with HS codes and a vendor is submitted
    Given a complete draft "STEEL" declaration
    When the declaration is submitted
    Then the request succeeds

  Scenario: Declared value at the tolerance is accepted
    Given a complete draft "NONE" declaration
    When the declared value is changed to 1650
    And the declaration is submitted
    Then the request succeeds

  Scenario: Declared value over the tolerance is rejected
    Given a complete draft "NONE" declaration
    When the declared value is changed to 1651
    And the declaration is submitted
    Then the request is rejected with "differs from the line total"

  Scenario: Resubmitting a rejected declaration stamps and sends again
    Given a submitted declaration
    When the authority responds "REJ"
    And the declaration is submitted
    Then the declaration status is "SUBM" with description "Submitted"
    And exactly 2 "declare_out" message was published for the declaration
