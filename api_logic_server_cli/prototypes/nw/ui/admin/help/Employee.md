# List page

**Fields that show only when they apply**

- Open **Steele**: there is a Dues field
- Open **Suyama**: there is none, because Suyama is Commissioned, not Hourly
- Edit Suyama, and change Employee Type to *Hourly*: Dues appears as you change it

Nobody set that up in the app. It comes from a rule, in `logic/logic_discovery/employee_types`: only Hourly employees have Dues. The same rule refuses Dues for anyone else.

- Edit Steele, change Employee Type to *Commissioned*, and save: the rule says no

**Photos**

An Employee's page shows a photo. The Cards view (upper right) shows them all.

**Relationships that are not in the database**

Employee has a Manager, and the people they manage. These are declared in `database/customize_models.py`.

**Derived attributes**

Proper Salary is not in the database, either. It is computed, also in `database/customize_models.py`.
