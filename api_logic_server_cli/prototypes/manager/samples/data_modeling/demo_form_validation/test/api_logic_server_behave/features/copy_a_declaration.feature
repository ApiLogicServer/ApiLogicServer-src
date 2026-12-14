Feature: Copy a Declaration

  Scenario: A copy has the lines and parties of its source, and starts as a Draft
    Given a new declaration at "YVR" with remarks "none" and declared value 100
    And the declaration has a line of 3 at 10
    And the declaration has a line of 2 at 25
    And the declaration has a Vendor party "Acme" in "Lyon", "FR"
    And the declaration is submitted
    When a declaration is created as a copy of it
    Then the request succeeds
    And the copy status is "Draft"
    And the copy amount_total is 80
    And the copy line_count is 2
    And the copy has 1 party
