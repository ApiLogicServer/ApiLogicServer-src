Feature: Check Credit

  Scenario: Order within the credit limit is accepted
    Given the Order to Cash process
      And a new Customer with credit limit 1000
     When sam places an Order of 5 Widget
     Then the request is accepted
      And the Item unit_price is 90
      And the Item amount is 450
      And the Order amount_total is 450
      And the Customer balance is 450

  Scenario: Order exactly at the credit limit is accepted
    Given the Order to Cash process
      And a new Customer with credit limit 900
     When sam places an Order of 10 Widget
     Then the request is accepted
      And the Customer balance is 900

  Scenario: Order over the credit limit is refused
    Given the Order to Cash process
      And a new Customer with credit limit 500
      And sam places an empty Order
     When sam adds 6 Widget to the Order
     Then the request is refused with "exceeds credit limit"
      And the Customer balance is 0

  Scenario: Raising a quantity over the credit limit is refused
    Given the Order to Cash process
      And a new Customer with credit limit 500
      And sam places an Order of 5 Widget
     When sam changes the Item quantity to 6
     Then the request is refused with "exceeds credit limit"
      And the Customer balance is 450

  Scenario: Changing a quantity adjusts the totals
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Gadget
     When sam changes the Item quantity to 3
     Then the request is accepted
      And the Item amount is 450
      And the Order amount_total is 450
      And the Customer balance is 450

  Scenario: Deleting an Item adjusts the totals
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Gadget
      And sam adds 1 Widget to the Order
     When sam deletes the Item
     Then the request is accepted
      And the Order amount_total is 300
      And the Customer balance is 300

  Scenario: Moving an Order to another Customer adjusts both balances
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And a second new Customer with credit limit 5000
      And sam places an Order of 2 Gadget
     When sam moves the Order to the second Customer
     Then the request is accepted
      And the Customer balance is 0
      And the second Customer balance is 300

  Scenario: Moving an Item to another Order adjusts both Orders
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Gadget
     When sam moves the Item to a new Order
     Then the request is accepted
      And the Order amount_total is 0
      And the new Order amount_total is 300
      And the Customer balance is 300

  Scenario: Changing the Product re-copies the price
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
     When sam changes the Item product to Gadget
     Then the request is accepted
      And the Item unit_price is 150
      And the Item amount is 300
      And the Customer balance is 300

  Scenario: Changing the price directly is refused
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
     When sam changes the Item unit_price to 1
     Then the request is refused with "unit_price comes from the Product"
      And the Item amount is 180

  Scenario: Shipping an Order takes it out of the balance
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Gadget
      And sam submits the Order
      And wes presses claim on the fulfillment task
     When wes presses ship on the fulfillment task
     Then the request is accepted
      And the Customer balance is 0

  Scenario: Cancelling an Order takes it out of the balance
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Gadget
     When sam presses cancel on the Order
     Then the request is accepted
      And the Order status is "Cancelled"
      And the Customer balance is 0
