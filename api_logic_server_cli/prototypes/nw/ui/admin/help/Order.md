# Record page

**Related names, not numbers**

The Order Details below show each Product's name. The [database](https://apilogicserver.github.io/Docs/Sample-Database/) holds only a product number, so the app looks up the name. You can [choose which column it shows](https://apilogicserver.github.io/Docs/Admin-Customization/).

**Change a line, and watch the total**

- Edit the first Order Detail, and choose a different Product
- Click the checkmark, and look at **Amount Total**. It changes at once
- That is not code. It is [this logic](https://apilogicserver.github.io/Docs/Tutorial/#logic)

**Buttons**

- Open an Order that is not Ready, such as one you added. Press **Make Ready** (upper right)
- **Ready** is now checked, and the button is gone
- The button is declared in `admin.yaml`, with no code. It is an ordinary update, so the rules run. If a rule refuses, you see its message
- Buttons can also call server methods, as in the `basic_demo_states` sample
