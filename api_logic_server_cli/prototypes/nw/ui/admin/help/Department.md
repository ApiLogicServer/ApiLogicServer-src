# List page

**Authorization: filters that apply everywhere**

You see 8 Departments as `admin`. Log out, and log in as `s1` (password `p`): you see 7.

Only the roles `sa` and `manager` see rows with a SecurityLevel above 0. This is declared once, in `security/declare_security.py`.
