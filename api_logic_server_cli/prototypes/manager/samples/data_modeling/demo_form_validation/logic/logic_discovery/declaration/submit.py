"""
Process: Declaration

Submit
    1. A Declaration can be Submitted only with an entry location
       and a declared value, and at least one Line.
    2. Every Party needs a name, city and country;
       a state and postal code when the country is US or CA;
       and an Importer needs a fax or an email.
    3. An email, if entered, must contain @.
    4. Show the user every error at once, not one at a time.

version: 1.0
created: 2026-12-14
created_by: claude-opus-5-5
"""

from logic_bank.logic_bank import Rule
from database import models


def declare_logic():
    submitted = lambda row: row.status == 'Submitted'

    # 1 (and 4: Rule.required collects - every failure in the transaction is reported together)
    Rule.required(on=models.Declaration,
                  columns=[models.Declaration.entry_location, models.Declaration.declared_value],
                  zero_is_empty=[models.Declaration.declared_value],
                  when=submitted, name="submit_required")
    Rule.constraint(validate=models.Declaration, when_condition=submitted,
                    as_condition=lambda row: row.line_count > 0,
                    error_msg="Declaration {row.id}: at least one Line is required to Submit",
                    collect=True, name="submit_has_lines")

    # 2
    Rule.required(on=models.Party, columns=[models.Party.name, models.Party.city, models.Party.country],
                  name="party_required")
    Rule.required(on=models.Party, columns=[models.Party.state, models.Party.postal_code],
                  when=lambda row: row.country in ('US', 'CA'), name="party_state_for_us_ca")
    Rule.required(on=models.Party, any_of=[models.Party.fax, models.Party.email],
                  when=lambda row: row.role == 'Importer', name="importer_contact")

    # 3
    Rule.constraint(validate=models.Party, as_condition=lambda row: row.email is None or '@' in row.email,
                    error_msg="Party {row.name}: email {row.email} is not valid", collect=True, name="email_format")
