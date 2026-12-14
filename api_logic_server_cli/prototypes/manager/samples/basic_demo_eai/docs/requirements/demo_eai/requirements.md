<!--
  src/prototypes/manager/samples/requirements/demo-eai/requirements.md
  Version: 1.3 (Dec 13, 2026) - Key diagram: the first image here (docs/images/demo-eai.png) is the system's key image;
    "implement reqs" copies it into the project and puts it in the readme's TL;DR.
  Version: 1.2 (Nov 19, 2026) - 6. Operations Dashboard: maintained daily totals (orders, messages, B2B requests); 2: record each request
  Executable Requirements spec — say "implement requirements docs/requirements/demo_eai" to run
-->

![demo_eai: orders from the Admin App, B2B partners and Kafka; rules check credit; shipped orders go out on Kafka](../../images/demo-eai.png)

## 1. Business Logic — Check Credit

```gherkin
Feature: Check Credit

  Scenario: Place an order
    Given a customer with a credit limit
    When an order is placed
    Then copy the price from the product
    And multiply by quantity to get the item amount
    And sum item amounts to get the order total
    And sum unpaid order totals to get the customer balance
    And reject if balance exceeds the credit limit
```

## 2. B2B API — Accept orders from external partners

```gherkin
Feature: B2B Order Integration

  Scenario: Accept order from external partner
    Given an inbound B2B order in partner format (message_formats/order_b2b.json)
    When the order is received via a Custom API endpoint named OrderB2B
    Then map Account to Customer by name
    And map Items.Name to Product by name
    And map Items.QuantityOrdered to Item.quantity
    And record each request, with its outcome, for the order flow dashboard
```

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


## 4. Kafka Publish — Notify shipping on dispatch

```gherkin
Feature: Kafka Publish Shipping Notification

  Scenario: Notify shipping when an order is dispatched
    Given an Order exists
    When date_shipped is set
    Then publish to Kafka topic order_shipping
    And use message_formats/order_shipping.json as the message shape
    And use by-example publish rather than key-only publish
```


## 5. Security

```gherkin
Feature: Row-Level Security
  Scenario: Sales role sees limited customers
    Given a user with the sales role
    When querying the Customer list
    Then only return customers where credit_limit >= 3000 or balance > 0
```

## 6. Operations Dashboard — Order flow

```gherkin
Feature: Order Flow Dashboard

  Scenario: Show that orders are flowing
    Given orders arrive through the B2B API and the Kafka topic order_b2b
    When an operator opens the Admin App home page
    Then maintain daily totals of orders (count and total amount), and of order_b2b messages and B2B requests
         (received, processed, rejected, and not yet done)
    And chart the daily totals for the last 30 days, showing a day with no activity as zero
    And date each Order, message and request when it arrives
    And show current data each time the page is opened
```


## 7. How to Test

- Without Kafka (the debug endpoint runs the same parse-and-save function the consumer uses):
```
curl "http://localhost:5656/consume_debug/order_b2b?file=docs/requirements/demo_eai/message_formats/order_b2b.json&mode=simulated"
```

- With live Kafka: say `verify message subscriptions`. It resets the topics first (messages left on the broker by earlier runs would otherwise be replayed), enables Kafka when a broker answers, sends the sample message live, and confirms the new order.
