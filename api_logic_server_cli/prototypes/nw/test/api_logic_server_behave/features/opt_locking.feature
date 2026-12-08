Feature: Optimistic Locking

   Scenario: Get Category
      Given Category: 1
      When Get Cat1
      Then Expected Cat1 Checksum

   Scenario: Valid Checksum
      Given Category: 1
      When Patch Valid Checksum
      Then Valid Checksum, Invalid Description

   Scenario: Missing Checksum
      Given Category: 1
      When Patch Missing Checksum
      Then Valid Checksum, Invalid Description

   Scenario: Invalid Checksum
      Given Category: 1
      When Patch Invalid Checksum
      Then Invalid Checksum    
   Scenario: Server Updates a Row Twice
      Given Category: 1
      When Server updates Cat1 twice in one transaction
      Then Server update accepted

   Scenario: Server Update Still Runs Rules
      Given Category: 1
      When Server updates Cat1 twice, the second to x
      Then Server update rejected by the Description rule
