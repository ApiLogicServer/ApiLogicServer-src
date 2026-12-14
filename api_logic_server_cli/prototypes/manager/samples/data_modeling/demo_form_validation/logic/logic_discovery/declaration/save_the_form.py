"""
Process: Declaration

Save the Form
    1. The form saves every field, blanks included. When a Declaration is saved,
       a blank entry location or remarks keeps the stored value,
       and so does a declared value of zero.

version: 1.0
created: 2026-12-14
created_by: claude-opus-5-5
"""

from logic_bank.extensions.rule_extensions import RuleExtension
from database import models


def declare_logic():
    # 1: a blank (or zero) incoming value keeps the stored one. An early event: the other rules see the kept values.
    RuleExtension.keep_old_if_empty(on=models.Declaration,
                                    columns=[models.Declaration.entry_location, models.Declaration.remarks],
                                    zero_is_empty=[models.Declaration.declared_value],
                                    name="keep_stored_values")
