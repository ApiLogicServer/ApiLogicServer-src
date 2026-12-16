Feature: Declaration Totals

  Scenario: Line value, total and count on a new line
    Given a draft declaration "D" for agency "NONE" with port "YVR" and value 1500
    When "D" gets a line of quantity 10 at 100 with HS "8482.10" from "DE"
    Then the request is accepted
    And the first line of "D" has value 1000
    And "D" field LINE_TOTAL_AMT is "1000"
    And "D" field LINE_CNT is "1"

  Scenario: Line value follows quantity and unit value
    Given a draft declaration "D" for agency "NONE" with port "YVR" and value 1500
    And "D" gets a line of quantity 10 at 100 with HS "8482.10" from "DE"
    When the first line of "D" is changed to quantity 12
    Then the first line of "D" has value 1200
    And "D" field LINE_TOTAL_AMT is "1200"
    When the first line of "D" is changed to unit value 50
    Then the first line of "D" has value 600
    And "D" field LINE_TOTAL_AMT is "600"

  Scenario: A missing unit value counts as 0
    Given a draft declaration "D" for agency "NONE" with port "YVR" and value 1500
    When "D" gets a line of quantity 10 with no unit value
    Then the first line of "D" has value 0
    And "D" field LINE_CNT is "1"

  Scenario: Deleting a line adjusts the total and count
    Given a draft declaration "D" for agency "NONE" with port "YVR" and value 1500
    And "D" gets a line of quantity 10 at 100 with HS "8482.10" from "DE"
    And "D" gets a line of quantity 50 at 10 with HS "4016.93" from "US"
    When the first line of "D" is deleted
    Then "D" field LINE_TOTAL_AMT is "500"
    And "D" field LINE_CNT is "1"

  Scenario: Moving a line adjusts both declarations
    Given a draft declaration "D" for agency "NONE" with port "YVR" and value 1500
    And a draft declaration "E" for agency "NONE" with port "YVR" and value 100
    And "D" gets a line of quantity 10 at 100 with HS "8482.10" from "DE"
    When the first line of "D" is moved to "E"
    Then "D" field LINE_TOTAL_AMT is "0"
    And "D" field LINE_CNT is "0"
    And "E" field LINE_TOTAL_AMT is "1000"
    And "E" field LINE_CNT is "1"
