<!-- Verbatim excerpt of docs/requirements/demo_eai/requirements.md, section 3: drives logic/logic_discovery/order_b2b_consume.py -->

## 3. Kafka Subscribe — Inbound orders from sales channel

```gherkin
Feature: Kafka Subscribe Order Integration

  Scenario: Accept inbound orders from sales channel
    Given an inbound order message in JSON format (message_formats/order_b2b.json)
    When the message is received from Kafka topic order_b2b
    Then map Account to Customer by name
    And map Items.Name to Product by name
    And map Items.QuantityOrdered to Item.quantity
```
