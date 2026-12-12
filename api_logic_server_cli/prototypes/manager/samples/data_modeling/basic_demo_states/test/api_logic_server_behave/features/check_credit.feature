Feature: Check Credit

  Scenario: Order within credit is accepted
    Given a new customer with credit limit 1000
    And a new order for the customer
    When the order has 2 Gadget
    Then the request succeeds
    And the Gadget item unit_price is 150
    And the Gadget item amount is 300
    And the order amount_total is 300
    And the customer balance is 300
    And the logic log contains "Adjusting customer: balance"

  Scenario: Balance exactly at the credit limit is accepted
    Given a new customer with credit limit 300
    And a new order for the customer
    When the order has 2 Gadget
    Then the request succeeds
    And the customer balance is 300

  Scenario: Order over credit is rejected
    Given a new customer with credit limit 300
    And a new order for the customer
    And the order has 2 Gadget
    When the order has 1 Widget
    Then the request is rejected with "exceeds credit"
    And the customer balance is 300

  Scenario: Item quantity change adjusts amounts and balance
    Given a new customer with credit limit 1000
    And a new order for the customer
    And the order has 2 Gadget
    When the Gadget quantity is changed to 3
    Then the request succeeds
    And the Gadget item amount is 450
    And the order amount_total is 450
    And the customer balance is 450

  Scenario: Deleting an item adjusts amounts and balance
    Given a new customer with credit limit 1000
    And a new order for the customer
    And the order has 2 Gadget
    And the order has 1 Widget
    When the Widget item is deleted
    Then the request succeeds
    And the order amount_total is 300
    And the order item_count is 1
    And the customer balance is 300

  Scenario: Changing an item's product re-copies its price
    Given a new customer with credit limit 1000
    And a new order for the customer
    And the order has 2 Gadget
    When the Gadget item product is changed to Widget
    Then the request succeeds
    And the Gadget item unit_price is 90
    And the Gadget item amount is 180
    And the customer balance is 180

  Scenario: Moving an item to another order adjusts both orders
    Given a new customer with credit limit 1000
    And a new order for the customer
    And the order has 2 Gadget
    And the order has 1 Widget
    And a second order for the customer
    When the Widget item is moved to the second order
    Then the request succeeds
    And the order amount_total is 300
    And the order item_count is 1
    And the second order amount_total is 90
    And the second order item_count is 1
    And the customer balance is 390

  Scenario: Moving an order to another customer adjusts both balances
    Given a new customer with credit limit 1000
    And a second customer with credit limit 1000
    And a new order for the customer
    And the order has 2 Gadget
    When the order is moved to the second customer
    Then the request succeeds
    And the customer balance is 0
    And the second customer balance is 300

  Scenario: Shipping an order removes it from the balance
    Given a new customer with credit limit 1000
    And a new order for the customer
    And the order has 2 Gadget
    When the order is submitted, invoiced, paid and shipped
    Then the request succeeds
    And the customer balance is 0
