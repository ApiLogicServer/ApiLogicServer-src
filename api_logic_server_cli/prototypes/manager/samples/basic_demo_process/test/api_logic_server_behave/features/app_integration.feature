Feature: App Integration

  Scenario: Shipping an Order sends its id to order_shipped
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
      And sam submits the Order
      And wes presses claim on the fulfillment task
     When wes presses ship on the fulfillment task
     Then the order_shipped messages for the Order number 1
      And the order_shipped message is the Order id only

  Scenario: Submitting an Order sends no message
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
     When sam submits the Order
     Then the order_shipped messages for the Order number 0

  Scenario: Changing a shipped Order sends no second message
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
      And sam submits the Order
      And wes presses claim on the fulfillment task
      And wes presses ship on the fulfillment task
     When sam sets the Order notes to "delivered to the back door"
     Then the request is accepted
      And the order_shipped messages for the Order number 1
