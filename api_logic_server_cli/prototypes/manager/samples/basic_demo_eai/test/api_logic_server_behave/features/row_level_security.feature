Feature: Row-Level Security

  Scenario: Sales sees customers with a high credit limit
    Given a new customer with credit limit 3000
    Then a sales user can see the customer

  Scenario: Sales sees customers with a balance
    Given a new customer with credit limit 1000
    And an unshipped order with 1 Widget
    Then a sales user can see the customer

  Scenario: Sales does not see low-limit customers with no balance
    Given a new customer with credit limit 1000
    Then a sales user cannot see the customer
