Feature: Order Approval

  Scenario: Submit over the threshold goes for approval
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 8 Gadget
     When sam submits the Order
     Then the request is accepted
      And the Order status is "Awaiting Approval"
      And the approval task is "Queued" for role "sales_manager"
      And the approval task respond_by is 2 days from now
      And the approval task created_by is "sam"
      And the Order has no fulfillment task

  Scenario: Approve lets it ship
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 8 Gadget
      And sam submits the Order
      And joe presses claim on the approval task
     When joe presses approve on the approval task
     Then the request is accepted
      And the approval task is "Approved" for role "sales_manager"
      And the approval task decided_by is "joe"
      And the Order status is "Ready to Ship"
      And the fulfillment task is "Queued" for role "warehouse"

  Scenario: Reject without a reason is refused
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 8 Gadget
      And sam submits the Order
      And joe presses claim on the approval task
     When joe presses reject on the approval task
     Then the request is refused with "Reject requires a reason"
      And the Order status is "Awaiting Approval"

  Scenario: Reject with a reason cancels the Order
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 8 Gadget
      And sam submits the Order
      And joe presses claim on the approval task
      And joe sets the approval task decision_comment to "too large for a new customer"
     When joe presses reject on the approval task
     Then the request is accepted
      And the approval task is "Rejected" for role "sales_manager"
      And the Order status is "Cancelled"
      And the Customer balance is 0
      And the Order has no fulfillment task

  Scenario: A late approval is escalated to the sales director
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 8 Gadget
      And sam submits the Order
      And joe presses claim on the approval task
     When the approval deadline passes
     Then the approval task is "Queued" for role "sales_director"
      And the approval task claimed_by is "None"
      And the approval task respond_by is 2 days from now
      And the timer cannot escalate the approval task again
      And joe cannot claim the approval task
      And pat presses claim on the approval task
      And pat presses approve on the approval task
      And the Order status is "Ready to Ship"

  Scenario: Cancelling a Awaiting Approval Order withdraws its task
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 8 Gadget
      And sam submits the Order
     When sam presses cancel on the Order
     Then the Order status is "Cancelled"
      And the approval task is "Withdrawn" for role "sales_manager"

  Scenario: An approval task cannot be posted directly
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 8 Gadget
     When joe posts an approval task for the Order
     Then the request is refused with "created by the rules"

  Scenario: Only the sales managers can claim an approval
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 8 Gadget
      And sam submits the Order
     When wes presses claim on the approval task
     Then the request is refused with "is for the sales_manager team"

  Scenario: You cannot approve your own request
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And joe places an Order of 8 Gadget
      And joe submits the Order
     When joe presses claim on the approval task
     Then the request is refused with "you cannot approve your own request"

  Scenario: You cannot approve an Order you placed, even if someone else submitted it
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And joe places an Order of 8 Gadget
      And sam submits the Order
     When joe presses claim on the approval task
     Then the request is refused with "you cannot approve your own request"

  Scenario: Only the holder can approve
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 8 Gadget
      And sam submits the Order
      And joe presses claim on the approval task
     When ann presses approve on the approval task
     Then the request is refused with "only the person who claimed it"
      And the Order status is "Awaiting Approval"

  Scenario: The deadline cannot be changed directly
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 8 Gadget
      And sam submits the Order
     When joe sets the approval task respond_by to "2030-01-01 00:00:00"
     Then the request is refused with "change only by Claim, Release and the escalation timer"

  Scenario: Escalation is only by the timer
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 8 Gadget
      And sam submits the Order
     When joe sets the approval task task_action to "escalate"
     Then the request is refused with "escalation is done by the timer"

  Scenario: An approval task cannot be withdrawn directly
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 8 Gadget
      And sam submits the Order
     When joe sets the approval task task_action to "withdraw"
     Then the request is refused with "withdrawn only by cancelling"

  Scenario: An approval task's record is kept
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 8 Gadget
      And sam submits the Order
     When joe sets the approval task created_by to "joe"
     Then the request is refused with "record"

  Scenario: Who decided cannot be set directly
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 8 Gadget
      And sam submits the Order
     When joe sets the approval task decided_by to "joe"
     Then the request is refused with "set only by Approve or Reject"

  Scenario: Only the holder writes the comment on an approval
    Given the Order to Cash process
      And a new Customer with credit limit 5000
      And sam places an Order of 8 Gadget
      And sam submits the Order
      And joe presses claim on the approval task
     When ann sets the approval task decision_comment to "approve it"
     Then the request is refused with "only the person holding it"

  Scenario: Only an admin changes the settings
    Given the Order to Cash process
     When joe sets the approval_threshold to 999999
     Then the request is refused with "Only an admin"

  Scenario: Only an admin changes the transitions
    Given the Order to Cash process
     When joe sets the condition of the submit transition to "never"
     Then the request is refused with "Only an admin"

  Scenario: Only an admin changes a credit limit
    Given the Order to Cash process
      And a new Customer with credit limit 1000
     When sam sets the Customer credit limit to 999999
     Then the request is refused with "Only an admin sets a Customer's credit limit"

  Scenario: An admin changes a credit limit
    Given the Order to Cash process
      And a new Customer with credit limit 1000
     When admin sets the Customer credit limit to 2000
     Then the request is accepted
