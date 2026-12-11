Feature: App Integration

  Scenario: Shipped order is published to Kafka
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 1 Gadget
    When the order is submitted, invoiced, paid and shipped
    Then the request succeeds
    And the logic log contains "Sending Order to Kafka topic 'order_shipping'"

  Scenario: Unshipped order change is not published
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 1 Gadget
    When the order notes are changed
    Then the request succeeds
    And the logic log does not contain "Sending Order to Kafka topic"
