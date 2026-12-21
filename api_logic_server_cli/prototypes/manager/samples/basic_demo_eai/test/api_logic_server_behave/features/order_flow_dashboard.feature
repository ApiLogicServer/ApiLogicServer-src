Feature: Order Flow Dashboard

  Scenario: A new order is counted in today's totals
    Given a new customer with credit limit 2000
    And today's totals are noted
    When an order is created with 2 Gadget
    Then today's order count rose by 1
    And today's order amount rose by 300

  Scenario: Changing an order's amount adjusts today's amount
    Given a new customer with credit limit 2000
    And an unshipped order with 2 Gadget
    And today's totals are noted
    When the item quantity is changed to 3
    Then today's order count rose by 0
    And today's order amount rose by 150

  Scenario: Deleting an order removes it from today's totals
    Given a new customer with credit limit 2000
    And an unshipped order with 2 Gadget
    And today's totals are noted
    When the order is deleted
    Then today's order count rose by -1
    And today's order amount rose by -300

  Scenario: Moving an order to another day adjusts both days
    Given a new customer with credit limit 2000
    And an unshipped order with 2 Gadget
    And today's totals are noted
    When the order is moved to day 2001-01-01
    Then today's order count rose by -1
    And today's order amount rose by -300
    And day 2001-01-01's order count rose by 1

  Scenario: A processed message is counted
    Given a new customer with credit limit 2000
    And today's totals are noted
    When an order message for that customer with 1 Widget and 1 Gadget is delivered to topic order_b2b
    Then the message is processed
    And today's message counts rose by received 1, processed 1, rejected 0, pending 0

  Scenario: A message set back to not processed is pending
    Given a new customer with credit limit 2000
    And an order message for that customer with 1 Widget is delivered to topic order_b2b
    And today's totals are noted
    When the message is set back to not processed
    Then today's message counts rose by received 0, processed -1, rejected 0, pending 1

  Scenario: A rejected message is counted, and clearing its error makes it pending (live Kafka only)
    Given a new customer with credit limit 2000
    And today's totals are noted
    When an order message for an unknown customer is delivered live to topic order_b2b
    Then the message is kept unprocessed with an error
    And today's message counts rose by received 1, processed 0, rejected 1, pending 0
    When the message error is cleared
    Then today's message counts rose by received 1, processed 0, rejected 0, pending 1

  Scenario: Accepted and rejected requests are counted
    Given a new customer with credit limit 400
    And today's totals are noted
    When a partner posts an order with 2 Gadget
    And a partner posts an order with 1 Thingamajig
    Then today's request counts rose by received 2, processed 1, rejected 1, pending 0

  Scenario: A request set back to not processed is pending
    Given a new customer with credit limit 2000
    And a partner posts an order with 1 Widget
    And today's totals are noted
    When the partner request is set back to not processed
    Then today's request counts rose by received 0, processed -1, rejected 0, pending 1

  Scenario: The dashboard charts the last 30 days
    Given a new customer with credit limit 2000
    Then the dashboard charts answer
