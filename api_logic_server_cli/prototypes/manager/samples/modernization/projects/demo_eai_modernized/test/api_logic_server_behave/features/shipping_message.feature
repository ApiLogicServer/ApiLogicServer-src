Feature: Shipping Message

  Scenario: Shipping an order publishes it
    Given a new customer "Ann" with credit limit 5000
    And an order for "Ann" is created with 1 Widget and 2 Gadget
    When the order is shipped
    Then 1 order_shipping message is published for the order
    And the message has total 390, the customer name, and items Widget then Gadget

  Scenario: An order inserted already shipped is published
    Given a new customer "Ann" with credit limit 5000
    When an order for "Ann" is created already shipped
    Then 1 order_shipping message is published for the order

  Scenario: Re-dating a shipped order does not publish again
    Given a new customer "Ann" with credit limit 5000
    And an order for "Ann" is created with 1 Widget
    And the order is shipped
    When the ship date is changed to another date
    Then 1 order_shipping message is published for the order

  Scenario: Changing an unshipped order does not publish
    Given a new customer "Ann" with credit limit 5000
    And an order for "Ann" is created with 1 Widget
    When the order notes are changed
    Then 0 order_shipping messages are published for the order
