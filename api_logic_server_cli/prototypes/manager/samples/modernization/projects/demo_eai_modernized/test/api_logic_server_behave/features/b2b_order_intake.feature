Feature: B2B Order Intake

  Scenario: A partner order posted to /OrderB2B is created and priced
    Given a new customer "Ann" with credit limit 5000
    When a partner order for "Ann" with 1 Widget and 2 Gadget is posted
    Then the post answers 201
    And the order total is 390
    And the order's CreatedOn is today
    And the balance of "Ann" is 390

  Scenario: A partner order for an unknown customer is rejected
    Given a new customer "Ann" with credit limit 5000
    When a partner order for an unknown account is posted
    Then the post answers 422 with "unknown customer"

  Scenario: A partner order with no Items is rejected
    Given a new customer "Ann" with credit limit 5000
    When a partner order for "Ann" with no Items is posted
    Then the post answers 400 with "order has no Items"

  Scenario: A partner order with an unknown product is rejected
    Given a new customer "Ann" with credit limit 5000
    When a partner order for "Ann" with an unknown product is posted
    Then the post answers 422 with "unknown product"

  Scenario: A partner order with a bad quantity is rejected
    Given a new customer "Ann" with credit limit 5000
    When a partner order for "Ann" with quantity 0 is posted
    Then the post answers 400 with "bad QuantityOrdered"
    And "Ann" has no orders

  Scenario: A partner order over the credit limit is rejected
    Given a new customer "Ann" with credit limit 100
    When a partner order for "Ann" with 1 Widget and 2 Gadget is posted
    Then the post answers 400 with "exceeds credit limit"
    And "Ann" has no orders

  Scenario: A partner order without a token is rejected
    Given a new customer "Ann" with credit limit 5000
    When a partner order for "Ann" is posted without a token
    Then the post answers 401

  Scenario: An inbound order message delivered to topic order_b2b creates the order
    Given a new customer "Ann" with credit limit 5000
    When an inbound order message for "Ann" with 1 Widget and 2 Gadget is delivered to topic order_b2b
    Then the message is consumed
    And "Ann" has 1 order with total 390

  Scenario: A rejected inbound message is recorded on its blob (live Kafka only)
    Given a new customer "Ann" with credit limit 5000
    When an inbound order message for "Ann" with an unknown product is delivered live to topic order_b2b
    Then the message blob is not processed and its error_text has "unknown product"
    And "Ann" has no orders

  Scenario: A REST order gets today's CreatedOn
    Given a new customer "Ann" with credit limit 5000
    When an order for "Ann" is created with 1 Widget
    Then the order's CreatedOn is today

  Scenario: A REST item with zero quantity is rejected
    Given a new customer "Ann" with credit limit 5000
    And an order for "Ann" is created with 1 Widget
    When an item with quantity 0 is added to the order
    Then the request is rejected with "must be positive"
    And the order total is 90
