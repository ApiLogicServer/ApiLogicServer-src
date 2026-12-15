Feature: Check Credit

  Scenario: Order within credit is accepted
    Given a Customer "C1" with credit limit 1000
    When an Order "O1" for "C1" gets 5 "Part"
    Then the change is accepted
    And Order "O1" amount_total is 500.00
    And Customer "C1" balance is 500.00

  Scenario: Balance equal to credit limit is accepted
    Given a Customer "C1" with credit limit 1000
    When an Order "O1" for "C1" gets 10 "Part"
    Then the change is accepted
    And Customer "C1" balance is 1000.00

  Scenario: Order over credit is rejected
    Given a Customer "C1" with credit limit 1000
    When an Order "O1" for "C1" gets 11 "Part"
    Then the change is rejected with "exceeds credit limit"
    And Customer "C1" balance is 0

  Scenario: Quantity raised over credit is rejected
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 5 "Part"
    When the quantity of Item "O1-1" is changed to 11
    Then the change is rejected with "exceeds credit limit"
    And Customer "C1" balance is 500.00

  Scenario: Quantity change adjusts amount, total and balance
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 5 "Part"
    When the quantity of Item "O1-1" is changed to 3
    Then the change is accepted
    And Item "O1-1" amount is 300.00
    And Order "O1" amount_total is 300.00
    And Customer "C1" balance is 300.00

  Scenario: Deleting an Item reduces total and balance
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 5 "Part"
    And Order "O1" gets 2 "Other Part"
    When Item "O1-2" is deleted
    Then the change is accepted
    And Order "O1" amount_total is 500.00
    And Customer "C1" balance is 500.00

  Scenario: Moving an Order to another Customer adjusts both balances
    Given a Customer "C1" with credit limit 1000
    And a Customer "C2" with credit limit 1000
    And an Order "O1" for "C1" with 4 "Part"
    When Order "O1" is moved to Customer "C2"
    Then the change is accepted
    And Customer "C1" balance is 0
    And Customer "C2" balance is 400.00

  Scenario: Moving an Item to another Order adjusts both totals
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 4 "Part"
    And an Order "O2" for "C1" with 1 "Part"
    When Item "O1-1" is moved to Order "O2"
    Then the change is accepted
    And Order "O1" amount_total is 0
    And Order "O2" amount_total is 500.00
    And Customer "C1" balance is 500.00

  Scenario: Cancelling an Order removes it from the balance
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 4 "Part"
    When "cancel" is done on Order "O1"
    Then the change is accepted
    And Order "O1" fulfillment_status is "Cancelled"
    And Customer "C1" balance is 0

  Scenario: Shipping an Order removes it from the balance
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 4 "Part"
    And Order "O1" went through "submit, invoice, pay"
    When "ship" is done on Order "O1"
    Then the change is accepted
    And Customer "C1" balance is 0

  Scenario: Unit price is copied from the Product
    Given a Customer "C1" with credit limit 1000
    When an Order "O1" for "C1" gets 2 "Other Part"
    Then Item "O1-1" unit_price is 50.00
    And Item "O1-1" amount is 100.00

  Scenario: Changing the Product re-copies the unit price
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Other Part"
    When the Product of Item "O1-1" is changed to "Part"
    Then the change is accepted
    And Item "O1-1" unit_price is 100.00
    And Order "O1" amount_total is 200.00
    And Customer "C1" balance is 200.00
