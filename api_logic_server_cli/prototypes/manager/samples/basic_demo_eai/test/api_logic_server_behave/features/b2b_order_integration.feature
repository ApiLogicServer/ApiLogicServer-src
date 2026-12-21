Feature: B2B Order Integration

  Scenario: Partner order is accepted and priced by the rules
    Given a new customer with credit limit 2000
    When a partner posts an order with 2 Widget and 1 Gadget
    Then the partner order is accepted
    And the customer balance is 330
    And the partner request is recorded as processed

  Scenario: Partner order over the credit limit is rejected
    Given a new customer with credit limit 100
    When a partner posts an order with 1 Thingamajig
    Then the partner order is rejected with "exceeds credit"
    And the customer balance is 0
    And the partner request is recorded with its error
