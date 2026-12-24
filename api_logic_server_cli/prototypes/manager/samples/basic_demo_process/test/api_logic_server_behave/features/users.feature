Feature: Users

  Scenario Outline: Each person in the process logs in
    When <user> logs in with password p
    Then the login succeeds

    Examples:
      | user |
      | sam  |
      | joe  |
      | ann  |
      | pat  |
      | wes  |
      | kim  |
