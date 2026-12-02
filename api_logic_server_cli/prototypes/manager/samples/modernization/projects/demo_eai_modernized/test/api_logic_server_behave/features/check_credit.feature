Feature: Check Credit

  Scenario: An order within the credit limit is accepted
    Given a new customer "Ann" with credit limit 1000
    When an order for "Ann" is created with 1 Widget
    Then the last request is accepted
    And the balance of "Ann" is 90

  Scenario: An order exactly at the credit limit is accepted
    Given a new customer "Ann" with credit limit 390
    When an order for "Ann" is created with 1 Widget and 2 Gadget
    Then the last request is accepted
    And the balance of "Ann" is 390

  Scenario: An order over the credit limit is rejected
    Given a new customer "Ann" with credit limit 1000
    When an order for "Ann" is created with 1 Thingamajig
    Then the request is rejected with "exceeds credit limit"
    And the balance of "Ann" is 0

  Scenario: Lowering the credit limit below the balance is rejected
    Given a new customer "Ann" with credit limit 5000
    And an order for "Ann" is created with 1 Widget and 2 Gadget
    When the credit limit of "Ann" is changed to 100
    Then the request is rejected with "exceeds credit limit"
    And the credit limit of "Ann" is 5000

  Scenario: A customer with no credit limit has no limit
    Given a new customer "Ann" with no credit limit
    When an order for "Ann" is created with 1 Thingamajig
    Then the last request is accepted
    And the balance of "Ann" is 5075

  Scenario: Shipping an order removes it from the balance
    Given a new customer "Ann" with credit limit 5000
    And an order for "Ann" is created with 1 Widget and 2 Gadget
    When the order is shipped
    Then the balance of "Ann" is 0

  Scenario: Unshipping an order adds it back to the balance
    Given a new customer "Ann" with credit limit 5000
    And an order for "Ann" is created with 1 Widget and 2 Gadget
    And the order is shipped
    When the order is unshipped
    Then the balance of "Ann" is 390

  Scenario: Moving an order to another customer adjusts both balances
    Given a new customer "Ann" with credit limit 5000
    And a new customer "Bob" with credit limit 5000
    And an order for "Ann" is created with 1 Widget and 2 Gadget
    When the order is moved to "Bob"
    Then the balance of "Ann" is 0
    And the balance of "Bob" is 390
