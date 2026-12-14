Feature: Audit

  Scenario: Changing the declared value is audited
    Given a new declaration at "YVR" with remarks "none" and declared value 100
    When the form is saved with entry location "YVR", remarks "none" and declared value 250
    Then the declaration has 1 audit row
    And the last audit row has old_declared_value 100 and declared_value 250

  Scenario: Changing other fields is not audited
    Given a new declaration at "YVR" with remarks "none" and declared value 100
    When the form is saved with entry location "YYZ", remarks "changed" and declared value 100
    Then the declaration has 0 audit rows
