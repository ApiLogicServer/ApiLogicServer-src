Feature: Security

  Scenario: A request without a token is rejected
    When customers are read without a token
    Then the read answers 401

  Scenario: The health check needs no token
    When the health check is called without a token
    Then the read answers 200

  Scenario: A sales user sees only qualifying customers
    Given a new customer "Low" with credit limit 1000
    And a new customer "High" with credit limit 5000
    When sales user s1 reads the customers
    Then the sales user sees "High"
    And the sales user does not see "Low"
