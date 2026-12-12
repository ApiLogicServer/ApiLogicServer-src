Feature: Order Fulfillment

  Scenario: New order starts Started and Unpaid
    Given a new customer with credit limit 5000
    When a new order for the customer
    Then the order fulfillment_status is "Started"
    And the order payment_status is "Unpaid"

  Scenario: Submit needs at least one item
    Given a new customer with credit limit 5000
    And a new order for the customer
    When sam performs submit on the order
    Then the request is rejected with "must have at least one Item"
    And the order fulfillment_status is "Started"

  Scenario: Submitting with 10 green units goes to Submitted
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 10 Green
    When sam performs submit on the order
    Then the request succeeds
    And the order green_quantity is 10
    And the order fulfillment_status is "Submitted"
    And the order date_submitted is set

  Scenario: Submitting with more than 10 green units goes to Discount Review
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 11 Green
    When sam performs submit on the order
    Then the request succeeds
    And the Green item green is true
    And the order green_quantity is 11
    And the order fulfillment_status is "Discount Review"
    And the logic log contains "fulfillment_status"

  Scenario: Green quantity follows quantity changes and deletes
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 5 Green
    And the order has 1 Gadget
    When the Green quantity is changed to 8
    Then the order green_quantity is 8
    And the Green item is deleted
    And the order green_quantity is 0

  Scenario: Changing an item to a green product counts its green units
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 4 Widget
    When the Widget item product is changed to Green
    Then the request succeeds
    And the Widget item green is true
    And the order green_quantity is 4

  Scenario: Changing a green item to a non-green product
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 4 Green
    When the Green item product is changed to Widget
    Then the request succeeds
    And the Green item green is false
    And the order green_quantity is 0

  Scenario: Only a manager may approve the discount
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 12 Green
    And sam performs submit on the order
    When s1 performs approve_discount on the order
    Then the request is rejected with "Only a manager may approve or reject a discount"
    And the order fulfillment_status is "Discount Review"
    And the order approved_by is not set
    And the order discount_percent is 0

  Scenario: Approving the discount reduces green items by 10%
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 12 Green
    And the order has 1 Gadget
    And sam performs submit on the order
    When sam performs approve_discount on the order
    Then the request succeeds
    And the order fulfillment_status is "Submitted"
    And the order approved_by is "sam"
    And the order date_approved is set
    And the order discount_percent is 10
    And the Green item discount_percent is 10
    And the Green item amount is 1177.2
    And the Gadget item amount is 150
    And the order amount_total is 1327.2
    And the customer balance is 1327.2

  Scenario: Approving keeps the submit time
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 12 Green
    And sam performs submit on the order
    And the order date_submitted is remembered
    When sam performs approve_discount on the order
    Then the request succeeds
    And the order date_submitted is unchanged
    And the order date_approved is set

  Scenario: Rejecting the discount keeps full price
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 12 Green
    And sam performs submit on the order
    When sam performs reject_discount on the order
    Then the request succeeds
    And the order fulfillment_status is "Submitted"
    And the order approved_by is not set
    And the order discount_percent is 0
    And the Green item discount_percent is 0
    And the order amount_total is 1308

  Scenario: Shipping before payment is rejected
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 1 Gadget
    And sam performs submit on the order
    When sam performs ship on the order
    Then the request is rejected with "must be Paid before it is Shipped"
    And the order fulfillment_status is "Submitted"

  Scenario: Paid order ships
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 1 Gadget
    When the order is submitted, invoiced, paid and shipped
    Then the request succeeds
    And the order fulfillment_status is "Shipped"
    And the order date_shipped is set

  Scenario: Cancelling a Started order
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 1 Gadget
    When sam performs cancel on the order
    Then the request succeeds
    And the order fulfillment_status is "Cancelled"
    And the customer balance is 0

  Scenario: The ship date is set only by Ship
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 1 Gadget
    When sam sets the order date_shipped to 2026-01-01
    Then the request is rejected with "date_shipped is set only by Ship"

  Scenario: Cancel is not allowed once Shipped
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 1 Gadget
    And the order is submitted, invoiced, paid and shipped
    When sam performs cancel on the order
    Then the request is rejected with "not allowed in fulfillment_status Shipped"

  Scenario: An action sent by PATCH (the action attribute)
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 1 Gadget
    When sam sets the order fulfillment_action to submit
    Then the request succeeds
    And the order fulfillment_status is "Submitted"

  Scenario: A rejected action sent by PATCH is a 400 with the reason
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 1 Gadget
    When sam sets the order fulfillment_action to ship
    Then the request is rejected with "action ship is not allowed"
    And the order fulfillment_status is "Started"

  Scenario: The discount is set only by Approve Discount
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 1 Gadget
    When sam sets the order discount_percent to 10
    Then the request is rejected with "the discount is set only by Approve Discount"
    And the order discount_percent is 0

  Scenario: An Item's discount follows its Order
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 11 Green
    When sam changes the Green item discount_percent to 50
    Then the request is rejected with "the discount follows its Order"
    And the Green item discount_percent is 0

  Scenario: State cannot be set directly
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 1 Gadget
    When the order fulfillment_status is set directly to Submitted
    Then the request is rejected with "use the action submit"

  Scenario: Order notes change while Started
    Given a new customer with credit limit 5000
    And a new order for the customer
    When the order notes are changed
    Then the request succeeds

  Scenario: Submitted order cannot be changed
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 1 Gadget
    And sam performs submit on the order
    When the order notes are changed
    Then the request is rejected with "can be changed only by its actions"
    And the Gadget quantity is changed to 2
    And the request is rejected with "can be changed only by its actions"
    And the order has 1 Widget
    And the request is rejected with "can be changed only by its actions"
