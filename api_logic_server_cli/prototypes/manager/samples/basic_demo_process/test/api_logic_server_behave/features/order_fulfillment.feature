Feature: Order Fulfillment

  Scenario: A new Order is Started
    Given a new Customer with credit limit 2000
    When sam creates an Order with 2 Gadget
    Then the Order status is "Started"
    And the Order has no fulfillment task

  Scenario: Submit without an Item is rejected
    Given a new Customer with credit limit 2000
    And sam creates an empty Order
    When sam presses submit on the Order
    Then the request is rejected with "has no Items"
    And the Order status is "Started"
    And the Order item_count is 0

  Scenario: Submitting an Order of exactly 1,000 needs no approval
    Given a new Customer with credit limit 2000
    And sam creates an Order with 5 Egyptian Cotton Sheets
    When sam presses submit on the Order
    Then the request succeeds
    And the Order status is "Ready to Ship"
    And the Order has no approval task
    And the fulfillment task is "Queued" for "warehouse"
    And the fulfillment task was created by "sam"

  Scenario: Warehouse ships an Order
    Given an Order of 2 Gadget ready to ship
    And wes presses claim on the fulfillment task
    And the fulfillment task is claimed by "wes"
    When wes presses ship on the fulfillment task
    Then the request succeeds
    And the fulfillment task is "Shipped" for "warehouse"
    And the fulfillment task was decided by "wes"
    And the Order status is "Shipped"
    And the Order date_shipped is today
    And the Customer balance is 0

  Scenario: Warehouse releases a claimed task
    Given an Order of 2 Gadget ready to ship
    And wes presses claim on the fulfillment task
    When wes presses release on the fulfillment task
    Then the request succeeds
    And the fulfillment task is "Queued" for "warehouse"
    And the fulfillment task is claimed by nobody

  Scenario: Sales cannot claim a warehouse task
    Given an Order of 2 Gadget ready to ship
    When sam presses claim on the fulfillment task
    Then the request is rejected with "is for the warehouse team"

  Scenario: Only the holder can ship
    Given an Order of 2 Gadget ready to ship
    And wes presses claim on the fulfillment task
    When kim presses ship on the fulfillment task
    Then the request is rejected with "only the person who claimed it"
    And the Order status is "Ready to Ship"

  Scenario: An Order cannot be shipped directly
    Given an Order of 2 Gadget ready to ship
    When sam sets the Order action to "ship"
    Then the request is rejected with "done on its fulfillment task"
    And the Order status is "Ready to Ship"

  Scenario: date_shipped cannot be set by hand
    Given a new Customer with credit limit 2000
    And sam creates an Order with 2 Gadget
    When sam sets the Order date_shipped to "2026-12-01"
    Then the request is rejected with "date_shipped is set only by Ship"
    And the Customer balance is 300

  Scenario: The status cannot be set directly
    Given a new Customer with credit limit 2000
    And sam creates an Order with 2 Gadget
    When sam sets the Order status to "Shipped"
    Then the request is rejected with "cannot change from Started to Shipped"

  Scenario: Cancelling a Started Order
    Given a new Customer with credit limit 2000
    And sam creates an Order with 2 Gadget
    When sam presses cancel on the Order
    Then the request succeeds
    And the Order status is "Cancelled"
    And the Customer balance is 0

  Scenario: Cancelling an Order awaiting approval
    Given an Order of 10 Gadget awaiting approval
    And joe presses claim on the approval task
    When sam presses cancel on the Order
    Then the request succeeds
    And the Order status is "Cancelled"
    And the approval task is "Withdrawn" for "sales_manager"
    And the Customer balance is 0

  Scenario: Cancelling an Order ready to ship
    Given an Order of 2 Gadget ready to ship
    When sam presses cancel on the Order
    Then the request succeeds
    And the Order status is "Cancelled"
    And the fulfillment task is "Withdrawn" for "warehouse"
    And the Customer balance is 0

  Scenario: A Shipped Order cannot be cancelled
    Given an Order of 2 Gadget ready to ship
    And wes presses claim on the fulfillment task
    And wes presses ship on the fulfillment task
    When sam presses cancel on the Order
    Then the request is rejected with "not allowed in order_status Shipped"
