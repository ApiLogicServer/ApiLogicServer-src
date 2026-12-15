Feature: App Integration

  Scenario: Shipping an Order Publishes to Kafka
    Given a customer with credit limit 5000
    And an order is placed with 2 Egyptian Cotton Sheets
    When the order is shipped
    Then the logic log shows a publish to topic order_shipping

  Scenario: Unshipped Order Does Not Publish
    Given a customer with credit limit 5000
    When an order is placed with 2 Egyptian Cotton Sheets
    Then the logic log shows no publish to topic order_shipping
