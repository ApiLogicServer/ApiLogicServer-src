Feature: Check Credit

  Scenario: Order within the credit limit is accepted
    Given a new Customer with credit limit 2000
    When sam creates an Order with 4 Gadget
    Then the request succeeds
    And the Item unit_price is 150
    And the Item amount is 600
    And the Order amount_total is 600
    And the Order item_count is 1
    And the Customer balance is 600
    And the logic log shows "balance as Sum"

  Scenario: Order exactly at the credit limit is accepted
    Given a new Customer with credit limit 1500
    When sam creates an Order with 10 Gadget
    Then the request succeeds
    And the Customer balance is 1500

  Scenario: Order over the credit limit is rejected
    Given a new Customer with credit limit 1000
    When sam creates an Order with 7 Gadget
    Then the request is rejected with "exceeds credit limit"
    And the Customer balance is 0

  Scenario: Raising a quantity over the credit limit is rejected
    Given a new Customer with credit limit 1000
    And sam creates an Order with 2 Gadget
    When sam changes the Item quantity to 7
    Then the request is rejected with "exceeds credit limit"
    And the Customer balance is 300

  Scenario: Changing a quantity adjusts the balance
    Given a new Customer with credit limit 2000
    And sam creates an Order with 2 Gadget
    When sam changes the Item quantity to 5
    Then the request succeeds
    And the Item amount is 750
    And the Order amount_total is 750
    And the Customer balance is 750

  Scenario: Deleting an Item reduces the balance
    Given a new Customer with credit limit 2000
    And sam creates an Order with 2 Gadget
    And sam adds 3 Widget to the Order
    When sam deletes the first Item
    Then the request succeeds
    And the Order amount_total is 270
    And the Order item_count is 1
    And the Customer balance is 270

  Scenario: Moving an Order to another Customer adjusts both balances
    Given a new Customer with credit limit 2000
    And sam creates an Order with 2 Gadget
    And a second new Customer with credit limit 2000
    When sam moves the Order to the second Customer
    Then the request succeeds
    And the Customer balance is 0
    And the second Customer balance is 300

  Scenario: Moving an Item to another Order adjusts both Orders
    Given a new Customer with credit limit 5000
    And sam creates an Order with 2 Gadget
    And sam creates a second Order with 1 Widget
    When sam moves the first Item to the second Order
    Then the request succeeds
    And the Order amount_total is 0
    And the Order item_count is 0
    And the second Order amount_total is 390
    And the second Order item_count is 2
    And the Customer balance is 390

  Scenario: Changing the Product re-copies the price
    Given a new Customer with credit limit 2000
    And sam creates an Order with 2 Gadget
    When sam changes the Item product to Widget
    Then the request succeeds
    And the Item unit_price is 90
    And the Item amount is 180
    And the Customer balance is 180
