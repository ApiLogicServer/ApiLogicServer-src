Feature: App Integration

  Scenario: Shipping an Order tells the shipping company
    Given an Order of 2 Gadget ready to ship
    And wes presses claim on the fulfillment task
    When wes presses ship on the fulfillment task
    Then the request succeeds
    And the Order status is "Shipped"
    And the Order id is sent to order_shipped once

  Scenario: No message before the Order ships
    Given an Order of 2 Gadget ready to ship
    When wes presses claim on the fulfillment task
    Then the request succeeds
    And nothing is sent to order_shipped

  Scenario: A cancelled Order sends no message
    Given an Order of 2 Gadget ready to ship
    When sam presses cancel on the Order
    Then the request succeeds
    And the Order status is "Cancelled"
    And nothing is sent to order_shipped

  Scenario: Changing a Shipped Order sends no second message
    Given an Order of 2 Gadget ready to ship
    And wes presses claim on the fulfillment task
    And wes presses ship on the fulfillment task
    When sam changes the Order notes
    Then the request succeeds
    And the Order id is sent to order_shipped once
