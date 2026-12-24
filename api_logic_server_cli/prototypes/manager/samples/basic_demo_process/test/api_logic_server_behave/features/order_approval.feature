Feature: Order Approval

  Scenario: Submitting an Order over 1,000 sends it for approval
    Given a new Customer with credit limit 5000
    And sam creates an Order with 10 Gadget
    When sam presses submit on the Order
    Then the request succeeds
    And the Order status is "Awaiting Approval"
    And the approval task is "Queued" for "sales_manager"
    And the approval task was created by "sam" for amount 1500
    And the approval task Respond By is 2 days from now
    And the Order has no fulfillment task
    And the logic log shows "SysTaskOrderApproval"

  Scenario: Sales manager claims, and a second claim is rejected
    Given an Order of 10 Gadget awaiting approval
    When joe presses claim on the approval task
    Then the request succeeds
    And the approval task is "Claimed" for "sales_manager"
    And the approval task is claimed by "joe"
    When ann presses claim on the approval task
    Then the request is rejected with "not allowed in task_status Claimed"

  Scenario: Warehouse cannot claim an approval
    Given an Order of 10 Gadget awaiting approval
    When wes presses claim on the approval task
    Then the request is rejected with "is for the sales_manager team"

  Scenario: Holder releases the task
    Given an Order of 10 Gadget awaiting approval
    And joe presses claim on the approval task
    When joe presses release on the approval task
    Then the request succeeds
    And the approval task is "Queued" for "sales_manager"
    And the approval task is claimed by nobody

  Scenario: Only the holder can approve
    Given an Order of 10 Gadget awaiting approval
    And joe presses claim on the approval task
    When ann presses approve on the approval task
    Then the request is rejected with "only the person who claimed it"

  Scenario: Sales manager approves
    Given an Order of 10 Gadget awaiting approval
    And joe presses claim on the approval task
    When joe presses approve on the approval task
    Then the request succeeds
    And the approval task is "Approved" for "sales_manager"
    And the approval task was decided by "joe" for amount 1500
    And the Order status is "Ready to Ship"
    And the fulfillment task is "Queued" for "warehouse"

  Scenario: Reject without a reason is refused
    Given an Order of 10 Gadget awaiting approval
    And joe presses claim on the approval task
    When joe presses reject on the approval task
    Then the request is rejected with "Reject requires a reason"
    And the Order status is "Awaiting Approval"

  Scenario: Sales manager rejects with a reason
    Given an Order of 10 Gadget awaiting approval
    And joe presses claim on the approval task
    And joe sets the approval task decision comment to "customer asked for too much"
    When joe presses reject on the approval task
    Then the request succeeds
    And the approval task is "Rejected" for "sales_manager"
    And the Order status is "Cancelled"
    And the Customer balance is 0
    And the Order has no fulfillment task

  Scenario: Approval not decided in time is escalated
    Given an Order of 10 Gadget awaiting approval
    And joe presses claim on the approval task
    When the approval's Respond By passes and the escalation timer runs
    Then the timer call succeeds
    And the approval task is "Queued" for "sales_director"
    And the approval task is claimed by nobody
    And the approval task was escalated
    And the approval task Respond By is 2 days from now
    When joe presses claim on the approval task
    Then the request is rejected with "is for the sales_director team"
    When pat presses claim on the approval task
    Then the request succeeds
    When the escalation timer runs again on the approval task
    Then the timer call is refused

  Scenario: A user cannot escalate
    Given an Order of 10 Gadget awaiting approval
    When joe sets the approval task action to "escalate"
    Then the request is rejected with "escalation is done by the timer"

  Scenario: A user cannot withdraw an approval task
    Given an Order of 10 Gadget awaiting approval
    When joe sets the approval task action to "withdraw"
    Then the request is rejected with "withdrawn only by cancelling its Order"

  Scenario: Claimed By cannot be set by hand
    Given an Order of 10 Gadget awaiting approval
    When ann sets the approval task claimed_by to "ann"
    Then the request is rejected with "change only by its actions"

  Scenario: An approval task cannot be created directly
    Given a new Customer with credit limit 5000
    And sam creates an Order with 2 Gadget
    When joe creates an approval task for the Order
    Then the request is rejected with "not directly"

  Scenario: An Order cannot be approved directly
    Given an Order of 10 Gadget awaiting approval
    When joe sets the Order action to "approve"
    Then the request is rejected with "done on its approval task"
    And the Order status is "Awaiting Approval"
