# Admin App: cards in swim lanes

**Date:** 2026-12-28

**Status:** idea (Val), not built. Take up later.

## TL;DR

- Show a table's cards in **lanes, one per value of a column** with a few known values, such as an Order's status. Agile planning tools do this.
- **Moving a card to another lane is an update.** The rules run, as for any other update.
- Where the table has declared states, **the lanes are the states**, and a move does what the **matching button** does.
- Generally useful for tables that **move through stages**; niche for plain lookups.
- Next: a **prototype** on Orders in `basic_demo_states`.

## 1. Where it helps

| | Examples | Useful? |
|---|---|---|
| **Work that moves through stages** | Orders, tasks, claims, tickets, applicants | Yes: you see what is waiting where, and move it on |
| **Plain lookups** | Customers by region, Products by category | Rarely: rows seldom move, so it is only a grouping |

A card needs only a name and a value or two, such as an amount. The lane says the rest. (Cards are now offered on every list, with or without a picture.)

## 2. Why it suits this product

We already declare what a lane view needs to know:

| Lane view | From |
|---|---|
| The lanes, and their order | The states (`Rule.state`, and its state table) |
| Where a card may go | The transition table: pick up a card, and only the allowed lanes light up |
| Whether this move is accepted | The rules: a refused card goes back to its lane, with the rule's message |

In the Live Demo, the workflow diagram would become something you can work in.

## 3. What a move does

- **The table has states and actions:** the move presses the matching button (Submit, Approve, Ship). It does not just set the column, because the action may also record who and when, or create the next task.
- **A plain lookup column:** the move updates that column.

## 4. When it appears

- **Automatically,** for a table with declared states.
- **One setting in `admin.yaml`,** for any other column.
- The list stays the default view.

## 5. Harder parts

- **Moves that need input:** Reject needs a reason, so the move has to ask for it.
- **Finished lanes grow forever:** show the count and the latest few.
- **Moves that belong to another table:** in `basic_demo_process`, approval is done on the task, not the Order. Dragging the Order to Approved has to be refused, with a message that says where to do it.
- **Two actions between the same two states:** ask which one. In `basic_demo_states`, both Approve Discount and Reject Discount go from Discount Review to Submitted.
- **The rules may choose the lane:** Submit goes to Submitted, or to Discount Review. The card should land where the rules put it, not where it was dropped.
- **Keyboard and touch:** a card also needs a "Move to" menu.

## 6. Prototype

On a private copy of `basic_demo_states`, where the states are on the Order itself:

1. Orders in lanes by fulfillment status, read from its state table.
2. Moving a card presses the matching action; other lanes are dimmed.
3. Try a refused move, and check that the message is clear.

Then decide whether to build it.
