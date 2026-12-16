"""
Feature: Submit

**R11. Required to submit.** A declaration can move to SUBM only with an entry port, a declared value (not 0), at least
one line and an importer party; when the importer's country is CA or US, it needs a province and a postal code.

**R12. Food agency.** When the agency is FOOD, every line needs an origin country and the importer needs an email.

**R13. Steel agency.** When the agency is STEEL, every line needs an HS code and there must be a vendor party.

**R14. Declared value matches the lines.** On submit, the declared value may differ from the line total by at most 10%.

**R15. All problems at once.** Submit reports every failing check of R11-R14 together, not just the first.

**R16. Submit time.** Moving to SUBM stamps the submit time.

**R17. Send to the customs authority.** After a submit commits, the declaration is sent to the authority:
`message_formats/declare_out.json`.

version: 1.0
created: 2026-12-15
created_by: claude-opus-5-5
"""

import datetime
from decimal import Decimal
from logic_bank.logic_bank import Rule
from database import models
import integration.kafka.kafka_producer as kafka_producer
from integration.kafka.kafka_publish_discovery import declaration_declare


def D(value) -> Decimal:
    """Any numeric value (Decimal from the database, float or int from the API, None) as a Decimal."""
    return Decimal(str(value or 0))


def declare_logic():
    submitted = lambda row: row.STATUS_CD == 'SUBM'

    # the child counts the checks read (reactive on every insert, update and delete of a line or party)
    Rule.count(derive=models.CUSTDECL.IMPORTER_CNT, as_count_of=models.CUSTDECLPARTY, where=lambda row: row.PARTY_TYPE_CD == 'IM')
    Rule.count(derive=models.CUSTDECL.VENDOR_CNT, as_count_of=models.CUSTDECLPARTY, where=lambda row: row.PARTY_TYPE_CD == 'VN')
    Rule.count(derive=models.CUSTDECL.IMPORTER_ADDR_MISSING_CNT, as_count_of=models.CUSTDECLPARTY, where=lambda row: row.PARTY_TYPE_CD == 'IM' and row.CTRY_CD in ('CA', 'US') and ( row.PROV_CD in (None, '') or row.POSTAL_CD in (None, '') ))
    Rule.count(derive=models.CUSTDECL.IMPORTER_EMAIL_MISSING_CNT, as_count_of=models.CUSTDECLPARTY, where=lambda row: row.PARTY_TYPE_CD == 'IM' and row.EMAIL_ADDR in (None, ''))
    Rule.count(derive=models.CUSTDECL.LINE_NO_ORIGIN_CNT, as_count_of=models.CUSTDECLLINE, where=lambda row: row.ORIGIN_CTRY_CD in (None, ''))
    Rule.count(derive=models.CUSTDECL.LINE_NO_HS_CNT, as_count_of=models.CUSTDECLLINE, where=lambda row: row.HS_CD in (None, ''))

    # R11 (and R15: Rule.required and every constraint below collect - the submit reports all failures together)
    Rule.required(on=models.CUSTDECL, columns=[models.CUSTDECL.ENTRY_PORT_CD, models.CUSTDECL.DECLARED_VALUE_AMT], zero_is_empty=[models.CUSTDECL.DECLARED_VALUE_AMT], when=submitted, name="submit_required")
    Rule.constraint(validate=models.CUSTDECL, when_condition=submitted, as_condition=lambda row: row.LINE_CNT > 0,
                    error_msg="Declaration {row.SHIPMENT_NBR}: at least one line is required to submit", collect=True, name="submit_has_lines")
    Rule.constraint(validate=models.CUSTDECL, when_condition=submitted, as_condition=lambda row: row.IMPORTER_CNT > 0,
                    error_msg="Declaration {row.SHIPMENT_NBR}: an importer party is required to submit", collect=True, name="submit_has_importer")
    Rule.constraint(validate=models.CUSTDECL, when_condition=submitted, as_condition=lambda row: row.IMPORTER_ADDR_MISSING_CNT == 0,
                    error_msg="Declaration {row.SHIPMENT_NBR}: an importer in CA or US needs a province and a postal code", collect=True, name="submit_importer_address")
    # R12
    Rule.constraint(validate=models.CUSTDECL, when_condition=submitted, as_condition=lambda row: row.AGENCY_CD != 'FOOD' or row.LINE_NO_ORIGIN_CNT == 0,
                    error_msg="Declaration {row.SHIPMENT_NBR}: FOOD - every line needs an origin country ({row.LINE_NO_ORIGIN_CNT} missing)", collect=True, name="food_line_origin")
    Rule.constraint(validate=models.CUSTDECL, when_condition=submitted, as_condition=lambda row: row.AGENCY_CD != 'FOOD' or row.IMPORTER_EMAIL_MISSING_CNT == 0,
                    error_msg="Declaration {row.SHIPMENT_NBR}: FOOD - the importer needs an email", collect=True, name="food_importer_email")
    # R13
    Rule.constraint(validate=models.CUSTDECL, when_condition=submitted, as_condition=lambda row: row.AGENCY_CD != 'STEEL' or row.LINE_NO_HS_CNT == 0,
                    error_msg="Declaration {row.SHIPMENT_NBR}: STEEL - every line needs an HS code ({row.LINE_NO_HS_CNT} missing)", collect=True, name="steel_line_hs_code")
    Rule.constraint(validate=models.CUSTDECL, when_condition=submitted, as_condition=lambda row: row.AGENCY_CD != 'STEEL' or row.VENDOR_CNT > 0,
                    error_msg="Declaration {row.SHIPMENT_NBR}: STEEL - a vendor party is required", collect=True, name="steel_has_vendor")
    # R14 (a missing declared value is reported by submit_required, not twice)
    Rule.constraint(validate=models.CUSTDECL, when_condition=submitted,
                    as_condition=lambda row: D(row.DECLARED_VALUE_AMT) == 0 or abs(D(row.DECLARED_VALUE_AMT) - D(row.LINE_TOTAL_AMT)) <= D(row.LINE_TOTAL_AMT) * D(models.SysConfig.current().value_tolerance_pct) / 100,
                    error_msg="Declaration {row.SHIPMENT_NBR}: declared value {row.DECLARED_VALUE_AMT} differs from the line total {row.LINE_TOTAL_AMT} by more than the tolerance", collect=True, name="declared_value_matches_lines")

    # R16
    Rule.formula(derive=models.CUSTDECL.SUBMIT_TMSTP, as_expression=lambda row: datetime.datetime.now(), when_condition=submitted)
    Rule.constraint(validate=models.CUSTDECL, as_condition=lambda row, logic_row: row.STATUS_CD == 'SUBM' and row.status_action == 'submit' or (not row.SUBMIT_TMSTP if logic_row.is_inserted() else not logic_row.are_attributes_changed([models.CUSTDECL.SUBMIT_TMSTP])),
                    error_msg="Declaration {row.SHIPMENT_NBR}: the submit time is set only by Submit", name="submit_time_by_submit")

    # R17: once, on the change into SUBM (a resubmit after REJD or TMOT sends again)
    Rule.after_flush_row_event(on_class=models.CUSTDECL, calling=kafka_producer.send_row_to_kafka, when_condition=submitted,
                               with_args={"topic": "declaration_declare", "mapper": declaration_declare}, name="declare_publish")
