Feature: Order Payment

  Scenario: New Order is Unpaid
    Given a Customer "C1" with credit limit 1000
    When an Order "O1" for "C1" gets 1 "Part"
    Then Order "O1" payment_status is "Unpaid"

  Scenario: Invoice a Submitted Order, then pay it
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    And Order "O1" went through "submit"
    When "invoice" is done on Order "O1"
    Then the change is accepted
    And Order "O1" payment_status is "Invoiced"
    When "pay" is done on Order "O1"
    Then the change is accepted
    And Order "O1" payment_status is "Paid"

  Scenario: Invoice before Submit is rejected
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    When "invoice" is done on Order "O1"
    Then the change is rejected with "must be Submitted before it is invoiced"
    And Order "O1" payment_status is "Unpaid"

  Scenario: Pay before Invoice is rejected
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    And Order "O1" went through "submit"
    When "pay" is done on Order "O1"
    Then the change is rejected
    And Order "O1" payment_status is "Unpaid"
