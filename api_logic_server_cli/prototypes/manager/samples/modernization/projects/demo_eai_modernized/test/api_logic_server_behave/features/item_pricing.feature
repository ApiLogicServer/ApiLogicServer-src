Feature: Item Pricing

  Scenario: Item price is copied from the product
    Given a new customer "Ann" with credit limit 5000
    When an order for "Ann" is created with 2 Widget
    Then the item unit price is 90
    And the item amount is 180

  Scenario: Changing the item's product re-copies the price
    Given a new customer "Ann" with credit limit 5000
    And an order for "Ann" is created with 1 Widget
    When the item's product is changed to Gadget
    Then the item unit price is 150
    And the order total is 150

  Scenario: A product price change does not reprice existing items
    Given a new customer "Ann" with credit limit 5000
    And a new product priced 10
    And an order for "Ann" is created with 3 of the new product
    When the new product's price is changed to 20
    Then the item unit price is 10
    And the order total is 30

  Scenario: Changing the quantity recomputes the amount
    Given a new customer "Ann" with credit limit 5000
    And an order for "Ann" is created with 1 Widget
    When the item quantity is changed to 3
    Then the item amount is 270
    And the order total is 270
