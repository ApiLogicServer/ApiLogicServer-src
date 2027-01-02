Feature: Employee Pay

  Scenario: Hourly salary is hours times rate
    Given logged in as u2
      And a Department with budget 100000
     When a hourly Employee is added with hours_worked=40,hourly_rate=50
     Then the Employee salary is 2000
      And the Employee union_dues is 0

  Scenario: Hourly union dues are hours times dues rate
    Given logged in as u2
      And a Department with budget 100000
      And a Union with dues rate 1.5
     When a hourly Employee is added with hours_worked=40,hourly_rate=50,union_id=union
     Then the Employee union_dues is 60

  Scenario: Changing hours re-derives salary
    Given logged in as u2
      And a Department with budget 100000
      And a Union with dues rate 1.5
      And a hourly Employee is added with hours_worked=40,hourly_rate=50,union_id=union
     When the Employee is changed with hours_worked=45
     Then the Employee salary is 2250
      And the Employee union_dues is 67.5
      And the Department total salary is 2250

  Scenario: Hourly salary at the cap is accepted
    Given logged in as u2
      And a Department with budget 100000
     When a hourly Employee is added with hours_worked=50,hourly_rate=100
     Then it is accepted
      And the Employee salary is 5000

  Scenario: Hourly salary over the cap is rejected
    Given logged in as u2
      And a Department with budget 100000
     When a hourly Employee is added with hours_worked=60,hourly_rate=100
     Then it is rejected with "exceeds the weekly maximum"

  Scenario: Raising hours over the cap is rejected
    Given logged in as u2
      And a Department with budget 100000
      And a hourly Employee is added with hours_worked=40,hourly_rate=100
     When the Employee is changed with hours_worked=60
     Then it is rejected with "exceeds the weekly maximum"

  Scenario: Commissioned salary is base plus commission
    Given logged in as u2
      And a Department with budget 100000
      And a commissioned Employee is added with base_salary=3000
     When an Order of 1200 is added for the Employee
      And an Order of 800 is added for the Employee
     Then the Employee commission_total is 2000
      And the Employee order_count is 2
      And the Employee salary is 5000
      And the Department total salary is 5000

  Scenario: Changing an Order amount adjusts commission
    Given logged in as u2
      And a Department with budget 100000
      And a commissioned Employee is added with base_salary=3000
      And an Order of 1200 is added for the Employee
     When the Order amount is changed to 1500
     Then the Employee commission_total is 1500
      And the Employee salary is 4500

  Scenario: Deleting an Order reduces commission
    Given logged in as u2
      And a Department with budget 100000
      And a commissioned Employee is added with base_salary=3000
      And an Order of 1200 is added for the Employee
     When the Order is deleted
     Then the Employee commission_total is 0
      And the Employee order_count is 0
      And the Employee salary is 3000

  Scenario: Joining a union sets dues
    Given logged in as u2
      And a Department with budget 100000
      And a Union with dues rate 1.5
      And a hourly Employee is added with hours_worked=40,hourly_rate=50
     When the Employee is changed with union_id=union
     Then it is accepted
      And the Employee union_dues is 60

  Scenario: Leaving the union sets dues to 0
    Given logged in as u2
      And a Department with budget 100000
      And a Union with dues rate 1.5
      And a hourly Employee is added with hours_worked=40,hourly_rate=50,union_id=union
     When the Employee is changed with union_id=none
     Then it is accepted
      And the Employee union_dues is 0

  Scenario: A new union dues rate re-derives members' dues
    Given logged in as u2
      And a Department with budget 100000
      And a Union with dues rate 1.5
      And a hourly Employee is added with hours_worked=40,hourly_rate=50,union_id=union
     When the Union dues rate is changed to 2
     Then the Employee union_dues is 80

  Scenario: Moving an Order adjusts both Employees
    Given logged in as u2
      And a Department with budget 100000
      And a commissioned Employee is added with base_salary=3000
      And an Order of 1200 is added for the Employee
      And a commissioned Employee is added with base_salary=1000
     When the Order is moved to the second Employee
     Then Employee 1 commission_total is 0
      And Employee 1 order_count is 0
      And Employee 1 salary is 3000
      And Employee 2 commission_total is 1200
      And Employee 2 order_count is 1
      And Employee 2 salary is 2200
      And the Department total salary is 5200

  Scenario: Salaried salary is entered
    Given logged in as u2
      And a Department with budget 100000
     When a salaried Employee is added with salary=6000
     Then the Employee salary is 6000

  Scenario: Unknown type is rejected
    Given logged in as u2
      And a Department with budget 100000
     When a contractor Employee is added with salary=1000
     Then it is rejected with "Employee type must be"

  Scenario: Salaried employee with an hourly rate is rejected
    Given logged in as u2
      And a Department with budget 100000
     When a salaried Employee is added with salary=3000,hourly_rate=50
     Then it is rejected with "Only hourly employees have hours worked"

  Scenario: Changing type keeps hourly columns is rejected
    Given logged in as u2
      And a Department with budget 100000
      And a hourly Employee is added with hours_worked=40,hourly_rate=50
     When the Employee is changed with Type=salaried,salary=3000
     Then it is rejected with "Only hourly employees have hours worked"

  Scenario: Salaried employee with a union is rejected
    Given logged in as u2
      And a Department with budget 100000
      And a Union with dues rate 1.5
     When a salaried Employee is added with salary=3000,union_id=union
     Then it is rejected with "Only hourly employees may have a union"

  Scenario: Hourly employee with a base salary is rejected
    Given logged in as u2
      And a Department with budget 100000
     When a hourly Employee is added with hours_worked=40,hourly_rate=50,base_salary=1000
     Then it is rejected with "Only commissioned employees have a base salary"

  Scenario: Order for an hourly employee is rejected
    Given logged in as u2
      And a Department with budget 100000
      And a hourly Employee is added with hours_worked=40,hourly_rate=50
     When an Order of 500 is added for the Employee
     Then it is rejected with "Only commissioned employees may have Orders"

  Scenario: Changing a commissioned employee with Orders to salaried is rejected
    Given logged in as u2
      And a Department with budget 100000
      And a commissioned Employee is added with base_salary=3000
      And an Order of 1200 is added for the Employee
     When the Employee is changed with Type=salaried,base_salary=none
     Then it is rejected with "Only commissioned employees may have Orders"

  Scenario: Changing a union member to salaried is rejected
    Given logged in as u2
      And a Department with budget 100000
      And a Union with dues rate 1.5
      And a hourly Employee is added with hours_worked=40,hourly_rate=50,union_id=union
     When the Employee is changed with Type=salaried,hours_worked=none,hourly_rate=none
     Then it is rejected with "Only hourly employees may have a union"
