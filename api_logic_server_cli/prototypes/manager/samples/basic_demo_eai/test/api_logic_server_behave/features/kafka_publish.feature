Feature: Kafka Publish Shipping Notification

  Scenario: Shipping an order publishes it to order_shipping
    Given a new customer with credit limit 2000
    And an unshipped order with 2 Gadget
    When the order is shipped
    Then the order is published to order_shipping once

  Scenario: An unshipped order is not published
    Given a new customer with credit limit 2000
    When an order is created with 2 Gadget
    And the order notes are changed
    Then the order is not published to order_shipping

  Scenario: Changing a shipped order does not publish it again
    Given a new customer with credit limit 2000
    And an unshipped order with 2 Gadget
    And the order is shipped
    When the order notes are changed
    Then the order is published to order_shipping once
