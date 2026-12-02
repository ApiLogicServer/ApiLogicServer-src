Feature: Order Total

  Scenario: Adding items totals the order
    Given a new customer "Ann" with credit limit 5000
    When an order for "Ann" is created with 1 Widget and 2 Gadget
    Then the order total is 390
    And the balance of "Ann" is 390

  Scenario: Deleting an item reduces the order total
    Given a new customer "Ann" with credit limit 5000
    And an order for "Ann" is created with 1 Widget and 2 Gadget
    When the Gadget item is deleted
    Then the order total is 90
    And the balance of "Ann" is 90

  Scenario: Moving an item to another order adjusts both orders
    Given a new customer "Ann" with credit limit 5000
    And an order for "Ann" is created with 1 Widget and 2 Gadget
    And a second order for "Ann" is created with 1 Widget
    When the Gadget item is moved to the second order
    Then the order total is 90
    And the second order total is 390
    And the balance of "Ann" is 480

  Scenario: Deleting an order deletes its items
    Given a new customer "Ann" with credit limit 5000
    And an order for "Ann" is created with 1 Widget and 2 Gadget
    When the order is deleted
    Then the order has no items left
    And the balance of "Ann" is 0

  Scenario: An order for an unknown customer is rejected
    Given a new customer "Ann" with credit limit 5000
    When an order is created for a customer that does not exist
    Then the request is rejected with "Missing Parent"

  Scenario: Product supplier count follows its supplier links
    Given a new product priced 10
    When a supplier link is added for the new product
    Then the new product's supplier count is 1
    When the supplier link is deleted
    Then the new product's supplier count is 0
