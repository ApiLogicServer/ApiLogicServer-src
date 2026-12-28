Feature: Order Fulfillment

  Scenario: A new Order is Started
    Given the Order to Cash process
      And a new Customer with credit limit 5000
     When sam places an Order of 1 Widget
     Then the Order status is "Started"
      And the Order has no fulfillment task

  Scenario: Item count follows the Items
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 1 Widget
      And sam adds 1 Gadget to the Order
      And the Order item_count is 2
     When sam deletes the Item
     Then the Order item_count is 1

  Scenario: Submitting an empty Order is refused
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an empty Order
     When sam submits the Order
     Then the request is refused with "needs at least one Item"
      And the Order status is "Started"

  Scenario: Submit under the threshold goes to the warehouse
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
     When sam submits the Order
     Then the request is accepted
      And the Order status is "Ready to Ship"
      And the Order has no approval task
      And the fulfillment task is "Queued" for role "warehouse"
      And the fulfillment task created_by is "sam"

  Scenario: Submit at exactly the threshold goes to the warehouse
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 5 Egyptian Cotton Sheets
     When sam submits the Order
     Then the Order amount_total is 1000
      And the Order status is "Ready to Ship"
      And the Order has no approval task

  Scenario: The warehouse ships the Order
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
      And sam submits the Order
      And wes presses claim on the fulfillment task
     When wes presses ship on the fulfillment task
     Then the request is accepted
      And the fulfillment task is "Shipped" for role "warehouse"
      And the fulfillment task decided_by is "wes"
      And the Order status is "Shipped"
      And the Order date_shipped is today

  Scenario: Releasing a warehouse task puts it back in the queue
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
      And sam submits the Order
      And wes presses claim on the fulfillment task
      And the fulfillment task claimed_by is "wes"
     When wes presses release on the fulfillment task
     Then the fulfillment task is "Queued" for role "warehouse"
      And the fulfillment task claimed_by is "None"

  Scenario: Cancelling a Ready to Ship Order withdraws its warehouse task
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
      And sam submits the Order
     When sam presses cancel on the Order
     Then the Order status is "Cancelled"
      And the fulfillment task is "Withdrawn" for role "warehouse"

  Scenario: A shipped Order cannot be cancelled
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
      And sam submits the Order
      And wes presses claim on the fulfillment task
      And wes presses ship on the fulfillment task
     When sam presses cancel on the Order
     Then the request is refused
      And the Order status is "Shipped"

  Scenario: A submitted Order's Items cannot change
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
      And sam submits the Order
     When sam changes the Item quantity to 3
     Then the request is refused with "cannot change"
      And the Order amount_total is 180

  Scenario: A submitted Order's Items cannot be swapped for the same total
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 3 Gadget
      And sam submits the Order
     When sam swaps the Item for 5 Widget
     Then the request is refused with "its Items cannot change"
      And the Order amount_total is 450

  Scenario: A submitted Order's Customer cannot change
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And a second new Customer with credit limit 5000
      And sam places an Order of 2 Widget
      And sam submits the Order
     When sam moves the Order to the second Customer
     Then the request is refused with "cannot change"
      And the second Customer balance is 0

  Scenario: A submitted Order cannot be deleted
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
      And sam submits the Order
     When sam deletes the Order
     Then the request is refused with "cannot change"

  Scenario: A Started Order can be deleted
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an empty Order
     When sam deletes the Order
     Then the request is accepted

  Scenario: Approving on the Order is refused
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 8 Gadget
      And sam submits the Order
     When sam sets the Order order_action to "approve"
     Then the request is refused with "is done on its task"
      And the Order status is "Awaiting Approval"

  Scenario: Shipping on the Order is refused
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
      And sam submits the Order
     When wes sets the Order order_action to "ship"
     Then the request is refused with "is done on its task"
      And the Order status is "Ready to Ship"

  Scenario: Setting date_shipped directly is refused
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
     When sam sets the Order date_shipped to "2026-12-01"
     Then the request is refused with "set only by Ship"
      And the Customer balance is 180

  Scenario: A warehouse task cannot be posted directly
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
     When wes posts a fulfillment task for the Order
     Then the request is refused with "created by the rules"

  Scenario: Only the warehouse can claim a warehouse task
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
      And sam submits the Order
     When sam presses claim on the fulfillment task
     Then the request is refused with "is for the warehouse team"

  Scenario: Only the holder can ship
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
      And sam submits the Order
      And wes presses claim on the fulfillment task
     When kim presses ship on the fulfillment task
     Then the request is refused with "only the person who claimed it"
      And the Order status is "Ready to Ship"

  Scenario: The holder cannot be changed directly
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
      And sam submits the Order
      And wes presses claim on the fulfillment task
     When kim sets the fulfillment task claimed_by to "kim"
     Then the request is refused with "change only by Claim and Release"

  Scenario: A warehouse task cannot be withdrawn directly
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
      And sam submits the Order
     When wes sets the fulfillment task task_action to "withdraw"
     Then the request is refused with "withdrawn only by cancelling"

  Scenario: A warehouse task's record is kept
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
      And sam submits the Order
     When wes sets the fulfillment task created_by to "wes"
     Then the request is refused with "record"

  Scenario: Who shipped cannot be set directly
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
      And sam submits the Order
     When wes sets the fulfillment task decided_by to "wes"
     Then the request is refused with "set only by Ship"

  Scenario: Only the holder writes the comment
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 2 Widget
      And sam submits the Order
      And wes presses claim on the fulfillment task
     When kim sets the fulfillment task decision_comment to "mine now"
     Then the request is refused with "only the person holding it"
