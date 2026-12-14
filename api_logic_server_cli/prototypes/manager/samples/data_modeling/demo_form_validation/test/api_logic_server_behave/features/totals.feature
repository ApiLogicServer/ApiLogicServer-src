Feature: Totals

  Scenario: Line amounts roll up to the declaration
    Given a new declaration at "YVR" with remarks "none" and declared value 100
    When the declaration has a line of 3 at 10
    And the declaration has a line of 2 at 25
    Then the declaration amount_total is 80
    And the declaration line_count is 2

  Scenario: Changing and deleting a line adjusts the totals
    Given a new declaration at "YVR" with remarks "none" and declared value 100
    And the declaration has a line of 3 at 10
    And the declaration has a line of 2 at 25
    When the first line's quantity is changed to 5
    Then the declaration amount_total is 100
    When the second line is deleted
    Then the declaration amount_total is 50
    And the declaration line_count is 1
