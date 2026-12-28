# List page

This is the [Northwind demo](https://apilogicserver.github.io/Docs/Sample-Database/). On this page:

- **Search** looks in several columns. Try `z`
- **Sort** by clicking a column heading
- **Pages** are at the bottom, for large results
- **Open a Customer:** clear the search, and click *Alfreds*. That page has its own help

**Authorization**

You see many rows as `admin`. Log out, and log in as `s1` (password `p`): only 1 is shown, per [authorization](https://apilogicserver.github.io/Docs/Security-Authorization/). See `security/declare_security.py`.

# Record page

**Several tables on one page**

This Customer's Orders are listed below. Click one to open it.

**Add an Order**

- Press **Add Order**. The Customer is already filled in
- Choose an Employee, and click the checkmark at the end of the row
- Click the new Order to open it. Its Order Date is set, by a rule
- Press **Add Order Detail**, choose a Product, enter a Quantity, and click the checkmark
- Look at the Order's **Amount Total**: the rules computed it

**Make the Order Ready**

- Come back to this Customer, and note the **Balance**. It does not include the new Order, because the Order is not Ready
- On the Order, press **Make Ready** (upper right)
- Look at the Balance again: it rose by the Order's Amount Total. That is a rule (the balance is the sum of the Ready Orders not yet shipped), not code in the button
