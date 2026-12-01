# erp: a large system, by process

A record of a real run: three business processes of an open-source ERP, recovered and rebuilt one at a time into one
rules-based project.  **For reading, not running:** the legacy system is not distributed here, and the recovered
requirements cite its source line by line, so they are not included either.  What is here is what you type (`sequence.txt`)
and the scripts it produced.

The legacy system: Java, with most of its business logic in the database (582 tables, about 80,000 lines of triggers
and procedures).  Each process was recovered in one AI session and rebuilt in another.

## What you type, and what it produces

**`sequence.txt` is what you type:** six commands, in order.  For each process, an extract line, then a run line (the
first process, which creates the project) or an add line (each later one).

Everything else here was **produced** by those commands.  Each extraction writes its process folder, including a
`create_script.txt`, which the run or add line then executes.  You never write those scripts; they are here so you can
see what a process's rebuild does:

| Process | Generated script | What it adds |
|---|---|---|
| 1. Order to credit | `erp_project_modernization/order_to_credit/create_script.txt` | Creates the project: orders, lines, taxes, prices, completion checks, the credit check |
| 2. Invoice to credit | `erp_project_modernization/invoice_to_credit/create_script.txt` | Invoices, their lines and taxes, completion.  Takes over two values the first process only read: the order line's invoiced quantity and the customer's credit used |
| 3. Invoice to cash | `erp_project_modernization/invoice_to_cash/create_script.txt` | Payment plans, payments, and applying a payment to open invoices (an allocation).  Takes over the invoice's paid amount |

"Takes over" is the part to watch: a value written by several processes (credit used: orders, invoices, payments) is
finished only when its last writer is modernized.  Each later script runs every earlier process's tests too, the
regression check, so a takeover that changes earlier behavior shows at once.

## Results

| | Order to credit | Invoice to credit | Invoice to cash | Together |
|---|---|---|---|---|
| Tables | 14 | 4 | 5 | 23 (about 4% of the system) |
| Requirements | 23 | 28 | 21 | 72 |
| Test scenarios run | 65 | 127 | 179 | 179 of 179 passing |
| AI time: extract + build | 10 + 22 min | 8 + 17 min | 9 + 19 min | about 1.5 hours |

Rules: 129.  Decisions asked of a person: 3 to 5 per process.  Each process cost about $11 in AI usage at API list prices.

Along the way, the extraction found logic a summary of the server code would miss (payments were applied to invoices
only in a browser script), and the rebuilds drove improvements to the rule engine (checks on a document's completion,
allocation over two rows).

See the [Modernization Overview](https://apilogicserver.github.io/Docs/Modernization-Overview/), "Large systems: by
process", for the method.
