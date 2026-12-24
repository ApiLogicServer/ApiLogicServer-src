# Behave Creates Executable Test Suite, Documentation

You can optionally use the Behave test framework to:

1. **Create and Run an Executable Test Suite:** in your IDE, create test definitions (similar to what is shown in the report below), and Python code to execute tests.  You can then execute your test suite with 1 command.

2. **Requirements and Test Documentation:** as shown below, you can then create a wiki report that documents your requirements, and the tests (**Scenarios**) that confirm their proper operation.

   * **Logic Documentation:** the report integrates your logic, including a logic report showing your logic (rules and Python), and a Logic Log that shows exactly how the rules executed.  Logic Doc can further contribute to Agile Collaboration.

<figure><img src="https://raw.githubusercontent.com/ApiLogicServer/Docs/main/docs/images/behave/behave-summary.png"  height="600"></figure>



[Behave](https://behave.readthedocs.io/en/stable/tutorial.html) is a framework for defining and executing tests.  It is based on [TDD (Test Driven Development)](http://dannorth.net/introducing-bdd/), an Agile approach for defining system requirements as executable tests.

&nbsp;&nbsp;

# Using Behave

<figure><img src="https://raw.githubusercontent.com/ApiLogicServer/Docs/main/docs/images/behave/TDD-ide.png?raw=true"></figure>

Behave is pre-installed with API Logic Server.  Use it as shown above:

1. Create `.feature` files to define ***Scenarios*** (aka tests) for ***Features*** (aka Stories)

2. Code `.py` files to implement Scenario tests

3. Run Test Suite: Launch Configuration `Behave Run`.  This runs all your Scenarios, and produces a summary report of your Features and the test results.

4. Report: Launch Configuration `Behave Report` to create the wiki file shown at the top of this page.

These steps are further defined, below.  Explore the samples in the sample project.

&nbsp;&nbsp;

## 1. Create `.feature` file to define Scenario

Feature (aka Story) files are designed to promote IT / business user collaboration.  

&nbsp;&nbsp;

## 2. Code `.py` file to implement test

Implement your tests in Python.  Here, the tests are largely _read existing data_, _run transaction_, and _test results_, using the API.  You can obtain the URLs from the swagger.

Key points:

* Link your scenario / implementations with annotations, as shown for _Order Placed with excessive quantity_.

* Include the `test_utils.prt()` call; be sure to use specify the scenario name as the 2nd argument.  This is what drives the name of the Logic Log file, discussed below.

* Optionally, include a Python docstring on your `when` implementation as shown above, delimited by `"""` strings (see _"Familiar logic pattern"_ in the screen shot, above). If provided, this will be written into the wiki report.

* Important: the system assumes the following line identifies the scenario_name; be sure to include it.

&nbsp;&nbsp;

## 3. Run Test Suite: Launch Configuration `Behave Run`

You can now execute your Test Suite.  Run the `Behave Run` Launch Configuration, and Behave will run all of the tests, producing the outputs (`behave.log` and `<scenario.logs>` shown above.

* Windows users will need to run `Windows Behave Run`

* You can run just 1 scenario using `Behave Scenario`

* You can set breakpoints in your tests

The server must be running for these tests.  Use the Launch Configuration `ApiLogicServer`, or `python api_logic_server_run.py`.  The latter does not run the debugger, which you may find more convenient since changes to your test code won't restart the server.

&nbsp;&nbsp;

## 4. Report: Launch Configuration `Behave Report'

Run this to create the wiki reports from the logs in step 3.


&nbsp;
&nbsp;


# Behave Logic Report
&nbsp;
&nbsp;
## Feature: About Sample  
  
&nbsp;
&nbsp;
### Scenario: Transaction Processing
&emsp;  Scenario: Transaction Processing  
&emsp;&emsp;    Given Sample Database  
&emsp;&emsp;    When Transactions are submitted  
&emsp;&emsp;    Then Enforce business policies with Logic (rules + code)  
<details markdown>
<summary>Tests - and their logic - are transparent.. click to see Logic</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Transaction Processing
```
```
**Logic Log** in Scenario: Transaction Processing
```
Logic Phase:		ROW LOGIC		(session=0x10a3778a0) (sqlalchemy before_flush)			 - 2025-10-24 08:44:43,794 - logic_logger - INF
..Customer[None] {Insert - client} id: None, name: Alice 1761320683776, balance: 0, credit_limit: 5000, email: None, email_opt_out: None  row: 0x10a56d050  session: 0x10a3778a0  ins_upd_dlt: ins, initial: ins - 2025-10-24 08:44:43,796 - logic_logger - INF
..Customer[None] {server aggregate_defaults: balance } id: None, name: Alice 1761320683776, balance: 0, credit_limit: 5000, email: None, email_opt_out: None  row: 0x10a56d050  session: 0x10a3778a0  ins_upd_dlt: ins, initial: ins - 2025-10-24 08:44:43,796 - logic_logger - INF
Logic Phase:		COMMIT LOGIC		(session=0x10a3778a0)   										 - 2025-10-24 08:44:43,796 - logic_logger - INF
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3778a0)   										 - 2025-10-24 08:44:43,803 - logic_logger - INF

```
</details>
  
&nbsp;
&nbsp;
## Feature: Order Processing with Business Logic  
  
&nbsp;
&nbsp;
### Scenario: Good Order Placed via B2B API
&emsp;  Scenario: Good Order Placed via B2B API  
&emsp;&emsp;    Given Customer "Alice" with balance 0 and credit limit 5000  
&emsp;&emsp;    When B2B order placed for "Alice" with 5 Widget  
&emsp;&emsp;    Then Customer balance should be 450  
    And Order amount_total should be 450  
    And Item amount should be 450  
    And Item unit_price should be 90  
<details markdown>
<summary>Tests - and their logic - are transparent.. click to see Logic</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Good Order Placed via B2B API
```
  Customer  
    1. Derive <class 'database.models.Customer'>.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None) - <function declare_logic.<locals>.<lambda> at 0x10b913ec0>)  
  Item  
    2. Derive <class 'database.models.Item'>.unit_price as Copy(product.unit_price)  
    3. Derive <class 'database.models.Item'>.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  Order  
    4. RowEvent Order.send_row_to_kafka()   
    5. Derive <class 'database.models.Order'>.amount_total as Sum(Item.amount Where  - None)  
```
**Logic Log** in Scenario: Good Order Placed via B2B API
```
Logic Phase:		ROW LOGIC		(session=0x10b932210, at=09:12:34.992, request=POST /api/OrderB2BEndPoint/OrderB2B) (sqlalchemy before_flush)			 - 2026-12-24 09:12:34,992 - logic_logger - INF
..Product[2] {Update - client} id: 2, name: Widget, unit_price: 90.0000000000  row: 0x10bb01470  session: 0x10b932210  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:34,992 - logic_logger - INF
..Order[None] {Insert - client} id: None, notes: Test order - Good Order Placed via B2B API, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10baae550  session: 0x10b932210  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:34,992 - logic_logger - INF
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: Test order - Good Order Placed via B2B API, customer_id: 6, CreatedOn: 2026-12-24 09:12:34.992674, date_shipped: None, amount_total: None  row: 0x10baae550  session: 0x10b932210  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:34,992 - logic_logger - INF
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: Test order - Good Order Placed via B2B API, customer_id: 6, CreatedOn: 2026-12-24 09:12:34.992674, date_shipped: None, amount_total: 0  row: 0x10baae550  session: 0x10b932210  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:34,992 - logic_logger - INF
..Item[None] {Insert - client} id: None, order_id: None, product_id: None, quantity: 5, amount: None, unit_price: None  row: 0x10bab8550  session: 0x10b932210  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:34,992 - logic_logger - INF
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: None, quantity: 5, amount: None, unit_price: 90.0000000000  row: 0x10bab8550  session: 0x10b932210  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:34,992 - logic_logger - INF
..Item[None] {Formula amount} id: None, order_id: None, product_id: None, quantity: 5, amount: 450.0000000000, unit_price: 90.0000000000  row: 0x10bab8550  session: 0x10b932210  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:34,992 - logic_logger - INF
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: Test order - Good Order Placed via B2B API, customer_id: 6, CreatedOn: 2026-12-24 09:12:34.992674, date_shipped: None, amount_total:  [0-->] 450.0000000000  row: 0x10baae550  session: 0x10b932210  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:34,993 - logic_logger - INF
......Customer[6] {Update - Adjusting customer: balance} id: 6, name: Alice 1798132354978, balance:  [0E-10-->] 450.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bab88d0  session: 0x10b932210  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:34,993 - logic_logger - INF
Logic Phase:		COMMIT LOGIC		(session=0x10b932210, at=09:12:34.993, request=POST /api/OrderB2BEndPoint/OrderB2B)   										 - 2026-12-24 09:12:34,993 - logic_logger - INF
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10b932210, at=09:12:34.994, request=POST /api/OrderB2BEndPoint/OrderB2B)   										 - 2026-12-24 09:12:34,994 - logic_logger - INF
..Order[8] {AfterFlush Event} id: 8, notes: Test order - Good Order Placed via B2B API, customer_id: 6, CreatedOn: 2026-12-24 09:12:34.992674, date_shipped: None, amount_total: 450.0000000000  row: 0x10baae550  session: 0x10b932210  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:34,994 - logic_logger - INF

```
</details>
  
&nbsp;
&nbsp;
### Scenario: Multi-Item Order via B2B API
&emsp;  Scenario: Multi-Item Order via B2B API  
&emsp;&emsp;    Given Customer "Bob" with balance 0 and credit limit 3000  
&emsp;&emsp;    When B2B order placed for "Bob" with 3 Widget and 2 Gadget  
&emsp;&emsp;    Then Customer balance should be 570  
    And Order amount_total should be 570  
<details markdown>
<summary>Tests - and their logic - are transparent.. click to see Logic</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Multi-Item Order via B2B API
```
  Customer  
    1. Derive <class 'database.models.Customer'>.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None) - <function declare_logic.<locals>.<lambda> at 0x10b913ec0>)  
  Item  
    2. Derive <class 'database.models.Item'>.unit_price as Copy(product.unit_price)  
    3. Derive <class 'database.models.Item'>.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  Order  
    4. RowEvent Order.send_row_to_kafka()   
    5. Derive <class 'database.models.Order'>.amount_total as Sum(Item.amount Where  - None)  
```
**Logic Log** in Scenario: Multi-Item Order via B2B API
```
Logic Phase:		ROW LOGIC		(session=0x10ba37020, at=09:12:35.016, request=POST /api/OrderB2BEndPoint/OrderB2B) (sqlalchemy before_flush)			 - 2026-12-24 09:12:35,016 - logic_logger - INF
..Product[1] {Update - client} id: 1, name: Gadget, unit_price: 150.0000000000  row: 0x10bb026d0  session: 0x10ba37020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,016 - logic_logger - INF
..Order[None] {Insert - client} id: None, notes: Multi-item order - Multi-Item Order via B2B API, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10bad7bd0  session: 0x10ba37020  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:35,016 - logic_logger - INF
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: Multi-item order - Multi-Item Order via B2B API, customer_id: 7, CreatedOn: 2026-12-24 09:12:35.016800, date_shipped: None, amount_total: None  row: 0x10bad7bd0  session: 0x10ba37020  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:35,016 - logic_logger - INF
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: Multi-item order - Multi-Item Order via B2B API, customer_id: 7, CreatedOn: 2026-12-24 09:12:35.016800, date_shipped: None, amount_total: 0  row: 0x10bad7bd0  session: 0x10ba37020  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:35,016 - logic_logger - INF
..Item[None] {Insert - client} id: None, order_id: None, product_id: 2, quantity: 3, amount: None, unit_price: None  row: 0x10bb19ad0  session: 0x10ba37020  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:35,016 - logic_logger - INF
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 2, quantity: 3, amount: None, unit_price: 90.0000000000  row: 0x10bb19ad0  session: 0x10ba37020  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:35,017 - logic_logger - INF
..Item[None] {Formula amount} id: None, order_id: None, product_id: 2, quantity: 3, amount: 270.0000000000, unit_price: 90.0000000000  row: 0x10bb19ad0  session: 0x10ba37020  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:35,017 - logic_logger - INF
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: Multi-item order - Multi-Item Order via B2B API, customer_id: 7, CreatedOn: 2026-12-24 09:12:35.016800, date_shipped: None, amount_total:  [0-->] 270.0000000000  row: 0x10bad7bd0  session: 0x10ba37020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,017 - logic_logger - INF
......Customer[7] {Update - Adjusting customer: balance} id: 7, name: Bob 1798132355008, balance:  [0E-10-->] 270.0000000000, credit_limit: 3000.0000000000, email: None, email_opt_out: None  row: 0x10bb19f50  session: 0x10ba37020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,017 - logic_logger - INF
..Item[None] {Insert - client} id: None, order_id: None, product_id: None, quantity: 2, amount: None, unit_price: None  row: 0x10bad40d0  session: 0x10ba37020  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:35,017 - logic_logger - INF
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: None, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10bad40d0  session: 0x10ba37020  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:35,017 - logic_logger - INF
..Item[None] {Formula amount} id: None, order_id: None, product_id: None, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10bad40d0  session: 0x10ba37020  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:35,017 - logic_logger - INF
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: Multi-item order - Multi-Item Order via B2B API, customer_id: 7, CreatedOn: 2026-12-24 09:12:35.016800, date_shipped: None, amount_total:  [270.0000000000-->] 570.0000000000  row: 0x10bad7bd0  session: 0x10ba37020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,017 - logic_logger - INF
......Customer[7] {Update - Adjusting customer: balance} id: 7, name: Bob 1798132355008, balance:  [270.0000000000-->] 570.0000000000, credit_limit: 3000.0000000000, email: None, email_opt_out: None  row: 0x10bb19f50  session: 0x10ba37020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,017 - logic_logger - INF
Logic Phase:		COMMIT LOGIC		(session=0x10ba37020, at=09:12:35.017, request=POST /api/OrderB2BEndPoint/OrderB2B)   										 - 2026-12-24 09:12:35,017 - logic_logger - INF
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ba37020, at=09:12:35.018, request=POST /api/OrderB2BEndPoint/OrderB2B)   										 - 2026-12-24 09:12:35,018 - logic_logger - INF
..Order[9] {AfterFlush Event} id: 9, notes: Multi-item order - Multi-Item Order via B2B API, customer_id: 7, CreatedOn: 2026-12-24 09:12:35.016800, date_shipped: None, amount_total: 570.0000000000  row: 0x10bad7bd0  session: 0x10ba37020  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:35,018 - logic_logger - INF

```
</details>
  
&nbsp;
&nbsp;
### Scenario: Item Quantity Change
&emsp;  Scenario: Item Quantity Change  
&emsp;&emsp;    Given Customer "Charlie" with balance 0 and credit limit 2000  
    And Order is created for "Charlie" with 5 Widget  
&emsp;&emsp;    When Item quantity changed to 10  
&emsp;&emsp;    Then Item amount should be 900  
    And Order amount_total should be 900  
    And Customer balance should be 900  
<details markdown>
<summary>Tests - and their logic - are transparent.. click to see Logic</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Item Quantity Change
```
  Customer  
    1. Derive <class 'database.models.Customer'>.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None) - <function declare_logic.<locals>.<lambda> at 0x10b913ec0>)  
  Item  
    2. Derive <class 'database.models.Item'>.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  Order  
    3. Derive <class 'database.models.Order'>.amount_total as Sum(Item.amount Where  - None)  
    4. RowEvent Order.send_row_to_kafka()   
```
**Logic Log** in Scenario: Item Quantity Change
```
Logic Phase:		ROW LOGIC		(session=0x10ba37bd0, at=09:12:35.042, request=PATCH /api/Item/13/) (sqlalchemy before_flush)			 - 2026-12-24 09:12:35,042 - logic_logger - INF
..Item[13] {Update - client} id: 13, order_id: 10, product_id: 2, quantity:  [5-->] 10, amount: 450.0000000000, unit_price: 90.0000000000  row: 0x10bb7c2d0  session: 0x10ba37bd0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,042 - logic_logger - INF
..Item[13] {Formula amount} id: 13, order_id: 10, product_id: 2, quantity:  [5-->] 10, amount:  [450.0000000000-->] 900.0000000000, unit_price: 90.0000000000  row: 0x10bb7c2d0  session: 0x10ba37bd0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,042 - logic_logger - INF
....Order[10] {Update - Adjusting order: amount_total} id: 10, notes: Test order - Item Quantity Change, customer_id: 8, CreatedOn: 2026-12-24, date_shipped: None, amount_total:  [450.0000000000-->] 900.0000000000  row: 0x10bb7cd50  session: 0x10ba37bd0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,042 - logic_logger - INF
......Customer[8] {Update - Adjusting customer: balance} id: 8, name: Charlie 1798132355025, balance:  [450.0000000000-->] 900.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10bb7da50  session: 0x10ba37bd0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,043 - logic_logger - INF
Logic Phase:		COMMIT LOGIC		(session=0x10ba37bd0, at=09:12:35.043, request=PATCH /api/Item/13/)   										 - 2026-12-24 09:12:35,043 - logic_logger - INF
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ba37bd0, at=09:12:35.043, request=PATCH /api/Item/13/)   										 - 2026-12-24 09:12:35,043 - logic_logger - INF
....Order[10] {AfterFlush Event} id: 10, notes: Test order - Item Quantity Change, customer_id: 8, CreatedOn: 2026-12-24, date_shipped: None, amount_total:  [450.0000000000-->] 900.0000000000  row: 0x10bb7cd50  session: 0x10ba37bd0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,043 - logic_logger - INF

```
</details>
  
&nbsp;
&nbsp;
### Scenario: Change Product in Item
&emsp;  Scenario: Change Product in Item  
&emsp;&emsp;    Given Customer "Alice" with balance 0 and credit limit 5000  
    And Order is created for "Alice" with 5 Widget  
&emsp;&emsp;    When Item product changed to "Gadget"  
&emsp;&emsp;    Then Item unit_price should be 150  
    And Item amount should be 750  
    And Order amount_total should be 750  
    And Customer balance should be 750  
<details markdown>
<summary>Tests - and their logic - are transparent.. click to see Logic</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Change Product in Item
```
  Customer  
    1. Derive <class 'database.models.Customer'>.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None) - <function declare_logic.<locals>.<lambda> at 0x10b913ec0>)  
  Item  
    2. Derive <class 'database.models.Item'>.unit_price as Copy(product.unit_price)  
    3. Derive <class 'database.models.Item'>.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  Order  
    4. RowEvent Order.send_row_to_kafka()   
    5. Derive <class 'database.models.Order'>.amount_total as Sum(Item.amount Where  - None)  
```
**Logic Log** in Scenario: Change Product in Item
```
Logic Phase:		ROW LOGIC		(session=0x10ba37680, at=09:12:35.064, request=PATCH /api/Item/14/) (sqlalchemy before_flush)			 - 2026-12-24 09:12:35,064 - logic_logger - INF
..Item[14] {Update - client} id: 14, order_id: 11, product_id:  [2-->] 1, quantity: 5, amount: 450.0000000000, unit_price: 90.0000000000  row: 0x10bb7d150  session: 0x10ba37680  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,064 - logic_logger - INF
..Item[14] {copy_rules for role: product - unit_price} id: 14, order_id: 11, product_id:  [2-->] 1, quantity: 5, amount: 450.0000000000, unit_price:  [90.0000000000-->] 150.0000000000  row: 0x10bb7d150  session: 0x10ba37680  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,064 - logic_logger - INF
..Item[14] {Formula amount} id: 14, order_id: 11, product_id:  [2-->] 1, quantity: 5, amount:  [450.0000000000-->] 750.0000000000, unit_price:  [90.0000000000-->] 150.0000000000  row: 0x10bb7d150  session: 0x10ba37680  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,064 - logic_logger - INF
....Order[11] {Update - Adjusting order: amount_total} id: 11, notes: Test order - Change Product in Item, customer_id: 9, CreatedOn: 2026-12-24, date_shipped: None, amount_total:  [450.0000000000-->] 750.0000000000  row: 0x10bb197d0  session: 0x10ba37680  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,065 - logic_logger - INF
......Customer[9] {Update - Adjusting customer: balance} id: 9, name: Alice 1798132355048, balance:  [450.0000000000-->] 750.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bb7e1d0  session: 0x10ba37680  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,065 - logic_logger - INF
Logic Phase:		COMMIT LOGIC		(session=0x10ba37680, at=09:12:35.065, request=PATCH /api/Item/14/)   										 - 2026-12-24 09:12:35,065 - logic_logger - INF
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ba37680, at=09:12:35.066, request=PATCH /api/Item/14/)   										 - 2026-12-24 09:12:35,066 - logic_logger - INF
....Order[11] {AfterFlush Event} id: 11, notes: Test order - Change Product in Item, customer_id: 9, CreatedOn: 2026-12-24, date_shipped: None, amount_total:  [450.0000000000-->] 750.0000000000  row: 0x10bb197d0  session: 0x10ba37680  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,066 - logic_logger - INF

```
</details>
  
&nbsp;
&nbsp;
### Scenario: Delete Item Reduces Order
&emsp;  Scenario: Delete Item Reduces Order  
&emsp;&emsp;    Given Customer "Bob" with balance 0 and credit limit 3000  
    And Order is created for "Bob" with 3 Widget and 2 Gadget  
&emsp;&emsp;    When First item is deleted  
&emsp;&emsp;    Then Order amount_total should be 300  
    And Customer balance should be 300  
<details markdown>
<summary>Tests - and their logic - are transparent.. click to see Logic</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Delete Item Reduces Order
```
  Customer  
    1. Derive <class 'database.models.Customer'>.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None) - <function declare_logic.<locals>.<lambda> at 0x10b913ec0>)  
  Order  
    2. Derive <class 'database.models.Order'>.amount_total as Sum(Item.amount Where  - None)  
    3. RowEvent Order.send_row_to_kafka()   
```
**Logic Log** in Scenario: Delete Item Reduces Order
```
Logic Phase:		ROW LOGIC		(session=0x10bb64490, at=09:12:35.092, request=DELETE /api/Item/15/) (sqlalchemy before_flush)			 - 2026-12-24 09:12:35,092 - logic_logger - INF
..Item[15] {Delete - client} id: 15, order_id: 12, product_id: 2, quantity: 3, amount: 270.0000000000, unit_price: 90.0000000000  row: 0x10bb199d0  session: 0x10bb64490  ins_upd_dlt: dlt, initial: dlt - 2026-12-24 09:12:35,092 - logic_logger - INF
....Order[12] {Update - Adjusting order: amount_total} id: 12, notes: Test order - Delete Item Reduces Order, customer_id: 10, CreatedOn: 2026-12-24, date_shipped: None, amount_total:  [570.0000000000-->] 300.0000000000  row: 0x10bb7e950  session: 0x10bb64490  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,092 - logic_logger - INF
......Customer[10] {Update - Adjusting customer: balance} id: 10, name: Bob 1798132355072, balance:  [570.0000000000-->] 300.0000000000, credit_limit: 3000.0000000000, email: None, email_opt_out: None  row: 0x10bb7c650  session: 0x10bb64490  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,093 - logic_logger - INF
Logic Phase:		COMMIT LOGIC		(session=0x10bb64490, at=09:12:35.093, request=DELETE /api/Item/15/)   										 - 2026-12-24 09:12:35,093 - logic_logger - INF
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bb64490, at=09:12:35.093, request=DELETE /api/Item/15/)   										 - 2026-12-24 09:12:35,093 - logic_logger - INF
....Order[12] {AfterFlush Event} id: 12, notes: Test order - Delete Item Reduces Order, customer_id: 10, CreatedOn: 2026-12-24, date_shipped: None, amount_total:  [570.0000000000-->] 300.0000000000  row: 0x10bb7e950  session: 0x10bb64490  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,093 - logic_logger - INF

```
</details>
  
&nbsp;
&nbsp;
### Scenario: Change Order Customer
&emsp;  Scenario: Change Order Customer  
&emsp;&emsp;    Given Customer "Alice" with balance 0 and credit limit 5000  
    And Customer "Bob" with balance 0 and credit limit 3000  
    And Order is created for "Alice" with 5 Widget  
&emsp;&emsp;    When Order customer changed to "Bob"  
&emsp;&emsp;    Then Customer "Alice" balance should be 0  
    And Customer "Bob" balance should be 450  
<details markdown>
<summary>Tests - and their logic - are transparent.. click to see Logic</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Change Order Customer
```
  Customer  
    1. Derive <class 'database.models.Customer'>.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None) - <function declare_logic.<locals>.<lambda> at 0x10b913ec0>)  
  Order  
    2. RowEvent Order.send_row_to_kafka()   
```
**Logic Log** in Scenario: Change Order Customer
```
Logic Phase:		ROW LOGIC		(session=0x10bb65590, at=09:12:35.113, request=PATCH /api/Order/13/) (sqlalchemy before_flush)			 - 2026-12-24 09:12:35,113 - logic_logger - INF
..Order[13] {Update - client} id: 13, notes: Test order - Change Order Customer, customer_id:  [11-->] 12, CreatedOn: 2026-12-24, date_shipped: None, amount_total: 450.0000000000  row: 0x10bb7ced0  session: 0x10bb65590  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,113 - logic_logger - INF
....Customer[12] {Update - Adjusting customer: balance, balance} id: 12, name: Bob 1798132355099, balance:  [0E-10-->] 450.0000000000, credit_limit: 3000.0000000000, email: None, email_opt_out: None  row: 0x10bb7f450  session: 0x10bb65590  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,113 - logic_logger - INF
....Customer[11] {Update - Adjusting Old customer} id: 11, name: Alice 1798132355097, balance:  [450.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bb7f650  session: 0x10bb65590  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,113 - logic_logger - INF
Logic Phase:		COMMIT LOGIC		(session=0x10bb65590, at=09:12:35.113, request=PATCH /api/Order/13/)   										 - 2026-12-24 09:12:35,113 - logic_logger - INF
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bb65590, at=09:12:35.114, request=PATCH /api/Order/13/)   										 - 2026-12-24 09:12:35,114 - logic_logger - INF
..Order[13] {AfterFlush Event} id: 13, notes: Test order - Change Order Customer, customer_id:  [11-->] 12, CreatedOn: 2026-12-24, date_shipped: None, amount_total: 450.0000000000  row: 0x10bb7ced0  session: 0x10bb65590  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,114 - logic_logger - INF

```
</details>
  
&nbsp;
&nbsp;
### Scenario: Ship Order Excludes from Balance
&emsp;  Scenario: Ship Order Excludes from Balance  
&emsp;&emsp;    Given Customer "Charlie" with balance 0 and credit limit 2000  
    And Order is created for "Charlie" with 2 Widget  
&emsp;&emsp;    When Order is shipped  
&emsp;&emsp;    Then Customer balance should be 0  
    And Order amount_total should be 180  
<details markdown>
<summary>Tests - and their logic - are transparent.. click to see Logic</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Ship Order Excludes from Balance
```
  Customer  
    1. Derive <class 'database.models.Customer'>.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None) - <function declare_logic.<locals>.<lambda> at 0x10b913ec0>)  
  Order  
    2. RowEvent Order.send_row_to_kafka()   
```
**Logic Log** in Scenario: Ship Order Excludes from Balance
```
Logic Phase:		ROW LOGIC		(session=0x10bb66140, at=09:12:35.131, request=PATCH /api/Order/14/) (sqlalchemy before_flush)			 - 2026-12-24 09:12:35,131 - logic_logger - INF
..Order[14] {Update - client} id: 14, notes: Test order - Ship Order Excludes from Balance, customer_id: 13, CreatedOn: 2026-12-24, date_shipped:  [None-->] 2025-10-22 00:00:00, amount_total: 180.0000000000  row: 0x10bb7f350  session: 0x10bb66140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,132 - logic_logger - INF
....Customer[13] {Update - Adjusting customer: balance} id: 13, name: Charlie 1798132355118, balance:  [180.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10bbdc6d0  session: 0x10bb66140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,132 - logic_logger - INF
Logic Phase:		COMMIT LOGIC		(session=0x10bb66140, at=09:12:35.132, request=PATCH /api/Order/14/)   										 - 2026-12-24 09:12:35,132 - logic_logger - INF
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bb66140, at=09:12:35.132, request=PATCH /api/Order/14/)   										 - 2026-12-24 09:12:35,132 - logic_logger - INF
..Order[14] {AfterFlush Event} id: 14, notes: Test order - Ship Order Excludes from Balance, customer_id: 13, CreatedOn: 2026-12-24, date_shipped:  [None-->] 2025-10-22 00:00:00, amount_total: 180.0000000000  row: 0x10bb7f350  session: 0x10bb66140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,132 - logic_logger - INF
..Order[14] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 14, notes: Test order - Ship Order Excludes from Balance, customer_id: 13, CreatedOn: 2026-12-24, date_shipped:  [None-->] 2025-10-22 00:00:00, amount_total: 180.0000000000  row: 0x10bb7f350  session: 0x10bb66140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,132 - logic_logger - INF

```
</details>
  
&nbsp;
&nbsp;
### Scenario: Unship Order Includes in Balance
&emsp;  Scenario: Unship Order Includes in Balance  
&emsp;&emsp;    Given Customer "Diana" with balance 0 and credit limit 5000  
    And Shipped order is created for "Diana" with 3 Gadget  
&emsp;&emsp;    When Order is unshipped  
&emsp;&emsp;    Then Customer balance should be 450  
    And Order amount_total should be 450  
<details markdown>
<summary>Tests - and their logic - are transparent.. click to see Logic</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Unship Order Includes in Balance
```
  Customer  
    1. Derive <class 'database.models.Customer'>.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None) - <function declare_logic.<locals>.<lambda> at 0x10b913ec0>)  
  Order  
    2. RowEvent Order.send_row_to_kafka()   
```
**Logic Log** in Scenario: Unship Order Includes in Balance
```
Logic Phase:		ROW LOGIC		(session=0x10ba378a0, at=09:12:35.150, request=PATCH /api/Order/15/) (sqlalchemy before_flush)			 - 2026-12-24 09:12:35,150 - logic_logger - INF
..Order[15] {Update - client} id: 15, notes: Test shipped order - Unship Order Includes in Balance, customer_id: 14, CreatedOn: 2026-12-24, date_shipped:  [2025-10-22-->] None, amount_total: 450.0000000000  row: 0x10bb7e8d0  session: 0x10ba378a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,150 - logic_logger - INF
....Customer[14] {Update - Adjusting customer: balance} id: 14, name: Diana 1798132355136, balance:  [0E-10-->] 450.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bb7c650  session: 0x10ba378a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,150 - logic_logger - INF
Logic Phase:		COMMIT LOGIC		(session=0x10ba378a0, at=09:12:35.150, request=PATCH /api/Order/15/)   										 - 2026-12-24 09:12:35,150 - logic_logger - INF
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ba378a0, at=09:12:35.150, request=PATCH /api/Order/15/)   										 - 2026-12-24 09:12:35,150 - logic_logger - INF
..Order[15] {AfterFlush Event} id: 15, notes: Test shipped order - Unship Order Includes in Balance, customer_id: 14, CreatedOn: 2026-12-24, date_shipped:  [2025-10-22-->] None, amount_total: 450.0000000000  row: 0x10bb7e8d0  session: 0x10ba378a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,150 - logic_logger - INF

```
</details>
  
&nbsp;
&nbsp;
### Scenario: Exceed Credit Limit Rejected
&emsp;  Scenario: Exceed Credit Limit Rejected  
&emsp;&emsp;    Given Customer "Silent" with balance 0 and credit limit 1000  
&emsp;&emsp;    When B2B order placed for "Silent" with 20 Widget  
&emsp;&emsp;    Then Order should be rejected  
    And Error message should contain "exceeds credit limit"  
<details markdown>
<summary>Tests - and their logic - are transparent.. click to see Logic</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Exceed Credit Limit Rejected
```
  Customer  
    1. Derive <class 'database.models.Customer'>.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None) - <function declare_logic.<locals>.<lambda> at 0x10b913ec0>)  
    2. Constraint Function: None   
  Item  
    3. Derive <class 'database.models.Item'>.unit_price as Copy(product.unit_price)  
    4. Derive <class 'database.models.Item'>.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  Order  
    5. Derive <class 'database.models.Order'>.amount_total as Sum(Item.amount Where  - None)  
```
**Logic Log** in Scenario: Exceed Credit Limit Rejected
```
Logic Phase:		ROW LOGIC		(session=0x10ba37350, at=09:12:35.159, request=POST /api/OrderB2BEndPoint/OrderB2B) (sqlalchemy before_flush)			 - 2026-12-24 09:12:35,159 - logic_logger - INF
..Product[2] {Update - client} id: 2, name: Widget, unit_price: 90.0000000000  row: 0x10bba4750  session: 0x10ba37350  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,159 - logic_logger - INF
..Order[None] {Insert - client} id: None, notes: Test order - Exceed Credit Limit Rejected, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10bb7e3d0  session: 0x10ba37350  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:35,159 - logic_logger - INF
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: Test order - Exceed Credit Limit Rejected, customer_id: 15, CreatedOn: 2026-12-24 09:12:35.159658, date_shipped: None, amount_total: None  row: 0x10bb7e3d0  session: 0x10ba37350  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:35,159 - logic_logger - INF
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: Test order - Exceed Credit Limit Rejected, customer_id: 15, CreatedOn: 2026-12-24 09:12:35.159658, date_shipped: None, amount_total: 0  row: 0x10bb7e3d0  session: 0x10ba37350  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:35,159 - logic_logger - INF
..Item[None] {Insert - client} id: None, order_id: None, product_id: None, quantity: 20, amount: None, unit_price: None  row: 0x10bb7f650  session: 0x10ba37350  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:35,159 - logic_logger - INF
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: None, quantity: 20, amount: None, unit_price: 90.0000000000  row: 0x10bb7f650  session: 0x10ba37350  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:35,159 - logic_logger - INF
..Item[None] {Formula amount} id: None, order_id: None, product_id: None, quantity: 20, amount: 1800.0000000000, unit_price: 90.0000000000  row: 0x10bb7f650  session: 0x10ba37350  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:12:35,159 - logic_logger - INF
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: Test order - Exceed Credit Limit Rejected, customer_id: 15, CreatedOn: 2026-12-24 09:12:35.159658, date_shipped: None, amount_total:  [0-->] 1800.0000000000  row: 0x10bb7e3d0  session: 0x10ba37350  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,159 - logic_logger - INF
......Customer[15] {Update - Adjusting customer: balance} id: 15, name: Silent 1798132355154, balance:  [0E-10-->] 1800.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10bb7ecd0  session: 0x10ba37350  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,160 - logic_logger - INF
......Customer[15] {Constraint Failure: Customer balance exceeds credit limit} id: 15, name: Silent 1798132355154, balance:  [0E-10-->] 1800.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10bb7ecd0  session: 0x10ba37350  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:12:35,160 - logic_logger - INF

```
</details>
  
&nbsp;&nbsp;  
/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/samples/basic_demo_sample/test/api_logic_server_behave/behave_run.py completed at December 24, 2026 09:12:3  