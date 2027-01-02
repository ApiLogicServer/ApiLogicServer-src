Feature: Military Compensation

  Scenario: Military stipend is years times the rate
    Given logged in as u2
      And a Department with budget 100000
     When a salaried Employee is added with salary=3000,military=yes,branch=Navy,rank=Lieutenant,service_years=4
     Then the Employee military_stipend is 400
      And the Employee total_compensation is 3400

  Scenario: Changing service years re-derives the stipend
    Given logged in as u2
      And a Department with budget 100000
      And a salaried Employee is added with salary=3000,military=yes,branch=Army,rank=Sergeant,service_years=4
     When the Employee is changed with service_years=6
     Then the Employee military_stipend is 600
      And the Employee total_compensation is 3600

  Scenario: Leaving military status clears the stipend
    Given logged in as u2
      And a Department with budget 100000
      And a salaried Employee is added with salary=3000,military=yes,branch=Army,rank=Sergeant,service_years=2
     When the Employee is changed with military=no,branch=none,rank=none,service_years=none
     Then it is accepted
      And the Employee military_stipend is 0
      And the Employee total_compensation is 3000

  Scenario: Non-military employee has no stipend
    Given logged in as u2
      And a Department with budget 100000
     When a salaried Employee is added with salary=3000
     Then the Employee military_stipend is 0
      And the Employee total_compensation is 3000

  Scenario: Military flag must be yes or no
    Given logged in as u2
      And a Department with budget 100000
     When a salaried Employee is added with salary=3000,military=maybe
     Then it is rejected with "Military must be yes or no"

  Scenario: Non-military employee with a branch is rejected
    Given logged in as u2
      And a Department with budget 100000
     When a salaried Employee is added with salary=3000,branch=Navy
     Then it is rejected with "Only military employees have a branch"

  Scenario: Unknown branch is rejected
    Given logged in as u2
      And a Department with budget 100000
     When a salaried Employee is added with salary=3000,military=yes,branch=Space,rank=Captain,service_years=2
     Then it is rejected with "Branch must be"

  Scenario: Military employee without a branch is rejected
    Given logged in as u2
      And a Department with budget 100000
     When a salaried Employee is added with salary=3000,military=yes,rank=Captain,service_years=2
     Then it is rejected with "Branch must be"
