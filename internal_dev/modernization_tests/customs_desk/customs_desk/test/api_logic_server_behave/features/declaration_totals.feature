Feature: Declaration Totals

  Scenario: Line is added
    Given a complete draft "NONE" declaration
    When a line with quantity 3 and unit value 20 is added
    Then the declaration line count is 3 and line total is 1560

  Scenario: Line quantity is changed
    Given a complete draft "NONE" declaration
    When the first line quantity is changed to 12
    Then the first line value is 1200
    And the declaration line count is 2 and line total is 1700

  Scenario: Line unit value is changed
    Given a complete draft "NONE" declaration
    When the first line unit value is changed to 110
    Then the first line value is 1100
    And the declaration line count is 2 and line total is 1600

  Scenario: Line with no quantity counts as 0
    Given a complete draft "NONE" declaration
    When a line with no quantity and unit value 99 is added
    Then the declaration line count is 3 and line total is 1500

  Scenario: Line is deleted
    Given a complete draft "NONE" declaration
    When the first line is deleted
    Then the declaration line count is 1 and line total is 500

  Scenario: Line is moved to another declaration
    Given a complete draft "NONE" declaration
    When the first line is moved to another draft declaration
    Then the declaration line count is 1 and line total is 500
    And the other declaration line count is 3 and line total is 2500
