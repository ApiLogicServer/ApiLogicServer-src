# Order State Transitions

An Order has two states, each moved by actions (buttons on the Order form). Arrows are labeled with the action;
`[...]` is a condition the rules check. Generated from `FULFILLMENT_ACTIONS` / `PAYMENT_ACTIONS` in
`logic/logic_discovery/order_to_cash/` (Dec 9 2026): regenerate if they change.

## Fulfillment (`Order.fulfillment_status`)

```mermaid
stateDiagram-v2
    [*] --> Started
    Started --> DiscountReview: Submit [more than 10 green units]
    Started --> Submitted: Submit [10 or fewer green units]
    DiscountReview --> Submitted: Approve Discount [manager] - green Items 10% off
    DiscountReview --> Submitted: Reject Discount [manager] - full price
    Submitted --> Shipped: Ship [Paid]
    Started --> Cancelled: Cancel
    DiscountReview --> Cancelled: Cancel
    Submitted --> Cancelled: Cancel
    Shipped --> [*]
    Cancelled --> [*]
    DiscountReview: Discount Review
    note right of Started
        Submit needs at least one Item.
        After Started, the Order and its Items
        change only by these actions.
    end note
```

## Payment (`Order.payment_status`)

```mermaid
stateDiagram-v2
    [*] --> Unpaid
    Unpaid --> Invoiced: Invoice [fulfillment Submitted]
    Invoiced --> Paid: Pay
    Paid --> [*]
```

The two states meet in two places: Invoice needs fulfillment Submitted, and Ship needs payment Paid.
