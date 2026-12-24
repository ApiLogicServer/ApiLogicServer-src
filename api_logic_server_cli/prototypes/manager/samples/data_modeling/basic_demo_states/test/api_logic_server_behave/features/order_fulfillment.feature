Feature: Order Fulfillment

  Scenario: New Order is Started
    Given a Customer "C1" with credit limit 1000
    When an Order "O1" for "C1" gets 1 "Part"
    Then Order "O1" fulfillment_status is "Started"

  Scenario: Submit without green goes to Submitted
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    When "submit" is done on Order "O1"
    Then the change is accepted
    And Order "O1" fulfillment_status is "Submitted"
    And Order "O1" date_submitted is set

  Scenario: Submit with over 10 green goes to Discount Review
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 11 "Green Part"
    When "submit" is done on Order "O1"
    Then the change is accepted
    And Order "O1" fulfillment_status is "Discount Review"

  Scenario: Exactly 10 green units go to Submitted
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 10 "Green Part"
    When "submit" is done on Order "O1"
    Then Order "O1" fulfillment_status is "Submitted"

  Scenario: Submit without Items is rejected
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1"
    When "submit" is done on Order "O1"
    Then the change is rejected with "must have at least one Item"
    And Order "O1" fulfillment_status is "Started"

  Scenario: Manager approves the discount
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 11 "Green Part"
    And Order "O1" gets 1 "Part"
    And Order "O1" went through "submit"
    When user "u2" does "approve_discount" on Order "O1"
    Then the change is accepted
    And Order "O1" fulfillment_status is "Submitted"
    And Order "O1" approved_by is "u2"
    And Order "O1" date_approved is set
    And Order "O1" discount_percent is 10
    And Item "O1-1" discount_percent is 10
    And Item "O1-1" amount is 99.00
    And Item "O1-2" discount_percent is 0
    And Order "O1" amount_total is 199.00
    And Customer "C1" balance is 199.00

  Scenario: Manager rejects the discount at full price
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 11 "Green Part"
    And Order "O1" went through "submit"
    When user "u2" does "reject_discount" on Order "O1"
    Then the change is accepted
    And Order "O1" fulfillment_status is "Submitted"
    And Order "O1" approved_by is not set
    And Order "O1" discount_percent is 0
    And Order "O1" amount_total is 110.00

  Scenario: Non-manager approval is rejected
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 11 "Green Part"
    And Order "O1" went through "submit"
    When user "admin" does "approve_discount" on Order "O1"
    Then the change is rejected with "Only a manager"
    And Order "O1" fulfillment_status is "Discount Review"

  Scenario: Non-manager rejection is rejected
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 11 "Green Part"
    And Order "O1" went through "submit"
    When user "admin" does "reject_discount" on Order "O1"
    Then the change is rejected with "Only a manager"

  Scenario: Ship before payment is rejected
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    And Order "O1" went through "submit"
    When "ship" is done on Order "O1"
    Then the change is rejected with "must be Paid before it ships"
    And Order "O1" fulfillment_status is "Submitted"

  Scenario: Ship after payment sets date_shipped
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    And Order "O1" went through "submit, invoice, pay"
    When "ship" is done on Order "O1"
    Then the change is accepted
    And Order "O1" fulfillment_status is "Shipped"
    And Order "O1" date_shipped is set

  Scenario: Ship from Started is not allowed
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    When "ship" is done on Order "O1"
    Then the change is rejected
    And Order "O1" fulfillment_status is "Started"

  Scenario: Cancel a Started Order
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    When "cancel" is done on Order "O1"
    Then Order "O1" fulfillment_status is "Cancelled"

  Scenario: Setting the state directly is rejected
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    When Order "O1" fulfillment_status is set directly to "Shipped"
    Then the change is rejected
    And Order "O1" fulfillment_status is "Started"

  Scenario: Green quantity counts green Items only
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 4 "Green Part"
    And Order "O1" gets 3 "Part"
    Then Order "O1" green_quantity is 4
    And Item "O1-1" green is True
    When the quantity of Item "O1-1" is changed to 6
    Then Order "O1" green_quantity is 6
    When Item "O1-1" is deleted
    Then Order "O1" green_quantity is 0

  Scenario: Green quantity follows a Product change
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 4 "Green Part"
    When the Product of Item "O1-1" is changed to "Part"
    Then the change is accepted
    And Item "O1-1" green is False
    And Order "O1" green_quantity is 0

  Scenario: Item count follows inserts and deletes
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 1 "Part"
    And Order "O1" gets 1 "Other Part"
    Then Order "O1" item_count is 2
    When Item "O1-2" is deleted
    Then Order "O1" item_count is 1

  Scenario: Order discount set directly is rejected
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Green Part"
    When Order "O1" discount_percent is set directly to 10
    Then the change is rejected with "set only by Approve Discount"

  Scenario: Item discount set directly is ignored
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Green Part"
    When Item "O1-1" discount_percent is set directly to 10
    Then the change is accepted
    And Item "O1-1" discount_percent is 0

  Scenario: date_shipped set directly is rejected
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    When Order "O1" date_shipped is set directly to "2026-12-01"
    Then the change is rejected with "set only by Ship"

  Scenario: Deleting a Started Order reduces the balance
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    When Order "O1" is deleted
    Then the change is accepted
    And Order "O1" no longer exists
    And Customer "C1" balance is 0

  Scenario: Deleting a Submitted Order is rejected
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    And Order "O1" went through "submit"
    When Order "O1" is deleted
    Then the change is rejected with "can be changed only by its actions"
    And Order "O1" fulfillment_status is "Submitted"

  Scenario: Notes change while Started is accepted
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    When Order "O1" notes is set directly to "rush"
    Then the change is accepted

  Scenario: Notes change after Submit is rejected
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    And Order "O1" went through "submit"
    When Order "O1" notes is set directly to "rush"
    Then the change is rejected with "can be changed only by its actions"

  Scenario: Item quantity after Submit is rejected
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    And Order "O1" went through "submit"
    When the quantity of Item "O1-1" is changed to 3
    Then the change is rejected with "no longer Started"

  Scenario: Adding an Item after Submit is rejected
    Given a Customer "C1" with credit limit 1000
    And an Order "O1" for "C1" with 2 "Part"
    And Order "O1" went through "submit"
    When Order "O1" gets 1 "Part"
    Then the change is rejected with "can be changed only by"
    And Order "O1" amount_total is 200.00
