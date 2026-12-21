Feature: Kafka Subscribe Order Integration

  Scenario: Order message for a known customer creates the order
    Given a new customer with credit limit 2000
    When an order message for that customer with 1 Widget and 1 Gadget is delivered to topic order_b2b
    Then the message is processed
    And the customer balance is 240

  Scenario: Order message for an unknown customer is kept with its error (live Kafka only)
    Given a new customer with credit limit 2000
    When an order message for an unknown customer is delivered live to topic order_b2b
    Then the message is kept unprocessed with an error
