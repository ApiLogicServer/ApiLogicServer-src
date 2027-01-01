Feature: Check Credit

  Scenario: Order within the credit limit is accepted
    Given a new customer with credit limit 1000
    When an order is created with 2 Widget and 1 Gadget
    Then the item unit prices are copied from the products
    And the order total is 330
    And the customer balance is 330

  Scenario: Order exactly at the credit limit is accepted
    Given a new customer with credit limit 300
    When an order is created with 2 Gadget
    Then the order is accepted
    And the customer balance is 300

  Scenario: Order over the credit limit is rejected
    Given a new customer with credit limit 100
    When an order is created with 2 Gadget
    Then the order is rejected with "exceeds credit"
    And the customer balance is 0

  Scenario: Raising an item quantity over the credit limit is rejected
    Given a new customer with credit limit 500
    And an unshipped order with 2 Gadget
    When the item quantity is changed to 10
    Then the change is rejected with "exceeds credit"
    And the customer balance is 300

  Scenario: Changing an item quantity adjusts the totals
    Given a new customer with credit limit 2000
    And an unshipped order with 2 Gadget
    When the item quantity is changed to 5
    Then the item amount is 750
    And the order total is 750
    And the customer balance is 750

  Scenario: Changing an item's product re-copies the price
    Given a new customer with credit limit 2000
    And an unshipped order with 2 Gadget
    When the item's product is changed to Widget
    Then the item unit price is 90
    And the item amount is 180
    And the order total is 180
    And the customer balance is 180

  Scenario: An item's unit price cannot be set directly
    Given a new customer with credit limit 2000
    And an unshipped order with 2 Gadget
    When the item unit price is set to 1
    Then the change is rejected with "comes from the Product"
    And the item unit price is 150

  Scenario: Adding an item adjusts the totals
    Given a new customer with credit limit 2000
    And an unshipped order with 2 Gadget
    When an item with 1 Doodad is added
    Then the order total is 410
    And the customer balance is 410

  Scenario: Deleting an item adjusts the totals
    Given a new customer with credit limit 2000
    And an unshipped order with 2 Gadget and 1 Widget
    When the first item is deleted
    Then the order total is 90
    And the customer balance is 90

  Scenario: Moving an item to another order adjusts both orders
    Given a new customer with credit limit 2000
    And an unshipped order with 2 Gadget and 1 Widget
    And a second unshipped order with 1 Doodad
    When the first item is moved to the second order
    Then the order total is 90
    And the second order total is 410
    And the customer balance is 500

  Scenario: Deleting an order reduces the balance
    Given a new customer with credit limit 2000
    And an unshipped order with 2 Gadget
    When the order is deleted
    Then the customer balance is 0

  Scenario: Moving an order to another customer adjusts both balances
    Given a new customer with credit limit 2000
    And an unshipped order with 2 Gadget
    And a second new customer with credit limit 2000
    When the order is moved to the second customer
    Then the customer balance is 0
    And the second customer balance is 300

  Scenario: Shipping an order removes it from the balance
    Given a new customer with credit limit 2000
    And an unshipped order with 2 Gadget
    When the order is shipped
    Then the customer balance is 0

  Scenario: Unshipping an order adds it back to the balance
    Given a new customer with credit limit 2000
    And an unshipped order with 2 Gadget
    And the order is shipped
    When the order is unshipped
    Then the customer balance is 300
