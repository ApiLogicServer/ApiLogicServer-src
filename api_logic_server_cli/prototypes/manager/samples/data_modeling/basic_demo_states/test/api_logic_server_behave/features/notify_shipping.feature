Feature: Notify Shipping

  Scenario: Shipping an Order publishes it
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    And Order "O1" went through "submit, invoice, pay"
    When "ship" is done on Order "O1"
    Then the change is accepted
    And the logic log shows "Sending Order to Kafka topic 'order_shipping'" once

  Scenario: Submitting an Order does not publish
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    When "submit" is done on Order "O1"
    Then the change is accepted
    And the logic log does not show "Sending Order to Kafka topic"

  Scenario: A shipped Order is not published again
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    And Order "O1" went through "submit, invoice, pay, ship"
    When Order "O1" notes is set directly to "late note"
    Then the change is rejected with "can be changed only by its actions"
    And the logic log shows "Sending Order to Kafka topic 'order_shipping'" once
