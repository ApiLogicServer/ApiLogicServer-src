Feature: Submit

  Scenario: Submit reports every missing field at once
    Given a new empty declaration
    When the declaration is submitted
    Then the request is rejected with "required: entry_location, declared_value"
    And the rejection also says "at least one Line is required to Submit"
    And the declaration status is "Draft"

  Scenario: A complete declaration is submitted
    Given a new declaration at "YVR" with remarks "none" and declared value 100
    And the declaration has a line of 1 at 100
    When the declaration is submitted
    Then the request succeeds
    And the declaration status is "Submitted"

  Scenario: A party reports every missing field at once
    Given a new declaration at "YVR" with remarks "none" and declared value 100
    When an Importer party "Ann" in "Austin", "US" with email "ann-at-example" is added
    Then the request is rejected with "required: state, postal_code"
    And the rejection also says "email ann-at-example is not valid"

  Scenario: An importer needs a fax or an email
    Given a new declaration at "YVR" with remarks "none" and declared value 100
    When an Importer party "Bob" in "Lyon", "FR" with no contact is added
    Then the request is rejected with "required: fax or email"

  Scenario: A complete party is accepted
    Given a new declaration at "YVR" with remarks "none" and declared value 100
    When an Importer party "Cy" in "Lyon", "FR" with email "cy@example.com" is added
    Then the request succeeds
