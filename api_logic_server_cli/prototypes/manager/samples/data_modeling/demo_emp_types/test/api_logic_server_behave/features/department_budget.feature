Feature: Department Budget

  Scenario: Salary rolls up to the Department
    Given logged in as u2
      And a Department with budget 100000
     When a salaried Employee is added with salary=3000
      And a salaried Employee is added with salary=4000
     Then the Department total salary is 7000

  Scenario: Changing a salary adjusts the Department
    Given logged in as u2
      And a Department with budget 100000
      And a salaried Employee is added with salary=3000
     When the Employee is changed with salary=5000
     Then the Department total salary is 5000

  Scenario: Deleting an Employee reduces the Department
    Given logged in as u2
      And a Department with budget 100000
      And a salaried Employee is added with salary=3000
      And a salaried Employee is added with salary=4000
     When the first Employee is deleted
     Then the Department total salary is 4000

  Scenario: Moving an Employee adjusts both Departments
    Given logged in as u2
      And a Department with budget 100000
      And a salaried Employee is added with salary=3000
      And a Department with budget 100000
     When the Employee is moved to the second Department
     Then Department 1 total salary is 0
      And Department 2 total salary is 3000

  Scenario: Total salary at the budget is accepted
    Given logged in as s1
      And a Department with budget 5000
     When a salaried Employee is added with salary=5000
     Then it is accepted
      And the Department total salary is 5000

  Scenario: Non-manager cannot exceed the budget
    Given logged in as s1
      And a Department with budget 5000
     When a salaried Employee is added with salary=6000
     Then it is rejected with "exceeds its budget"

  Scenario: Manager may exceed the budget
    Given logged in as u2
      And a Department with budget 5000
     When a salaried Employee is added with salary=6000
     Then it is accepted
      And the Department total salary is 6000
