Feature: Order Payment

  Scenario: Invoice before submit is rejected
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 1 Gadget
    When sam performs invoice on the order
    Then the request is rejected with "must be Submitted before it is Invoiced"
    And the order payment_status is "Unpaid"

  Scenario: Pay before invoice is rejected
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 1 Gadget
    And sam performs submit on the order
    When sam performs pay on the order
    Then the request is rejected with "not allowed in payment_status Unpaid"

  Scenario: Submitted order is invoiced and paid
    Given a new customer with credit limit 5000
    And a new order for the customer
    And the order has 1 Gadget
    And sam performs submit on the order
    When sam performs invoice on the order
    Then the request succeeds
    And the order payment_status is "Invoiced"
    And sam performs pay on the order
    And the order payment_status is "Paid"
