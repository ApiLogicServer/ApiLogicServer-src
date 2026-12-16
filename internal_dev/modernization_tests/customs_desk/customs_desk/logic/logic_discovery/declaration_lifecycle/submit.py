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
created: 2026-12-16T04:44:15Z
created_by: claude-opus-5-5 (customs_desk modernization test, build only)
"""

import datetime
from decimal import Decimal
from logic_bank.logic_bank import Rule
from database import models
import integration.kafka.kafka_producer as kafka_producer
from integration.kafka.kafka_publish_discovery import declare_out


def D(value) -> Decimal:
    """Any numeric value (Decimal from the database, float or int from the API, None) as a Decimal."""
    return Decimal(str(value or 0))


def declare_logic():
    """Submit: the checks of moving to SUBM (all collected, R15), the submit time, and the message to the authority."""

    # Existence checks (R11 importer, R13 vendor): counts on the parties, adjusted as the grid is edited
    Rule.count(derive=models.CUSTDECL.IMPORTER_CNT, as_count_of=models.CUSTDECLPARTY, where=lambda row: row.PARTY_TYPE_CD == 'IM')
    Rule.count(derive=models.CUSTDECL.VENDOR_CNT, as_count_of=models.CUSTDECLPARTY, where=lambda row: row.PARTY_TYPE_CD == 'VN')

    # R11 header fields, and the parties and lines (R11 - R13), each naming every empty field; collected (R15)
    Rule.required(on=models.CUSTDECL, columns=[models.CUSTDECL.ENTRY_PORT_CD, models.CUSTDECL.DECLARED_VALUE_AMT], zero_is_empty=[models.CUSTDECL.DECLARED_VALUE_AMT], when=lambda row: row.STATUS_CD == 'SUBM', name="required_to_submit")
    Rule.constraint(validate=models.CUSTDECL, as_condition=lambda row: row.STATUS_CD != 'SUBM' or row.LINE_CNT > 0, error_msg="Declaration {row.SHIPMENT_NBR}: at least one line is required to submit", name="line_required_to_submit", collect=True)
    Rule.constraint(validate=models.CUSTDECL, as_condition=lambda row: row.STATUS_CD != 'SUBM' or row.IMPORTER_CNT > 0, error_msg="Declaration {row.SHIPMENT_NBR}: an importer party is required to submit", name="importer_required_to_submit", collect=True)
    Rule.required(on=models.CUSTDECLPARTY, columns=[models.CUSTDECLPARTY.PROV_CD, models.CUSTDECLPARTY.POSTAL_CD], when=lambda row: row.DECL_O.STATUS_CD == 'SUBM' and row.PARTY_TYPE_CD == 'IM' and row.CTRY_CD in ('CA', 'US'), name="importer_address_ca_us")  # R11

    # R12 FOOD
    Rule.required(on=models.CUSTDECLLINE, columns=[models.CUSTDECLLINE.ORIGIN_CTRY_CD], when=lambda row: row.DECL_O.STATUS_CD == 'SUBM' and row.DECL_O.AGENCY_CD == 'FOOD', name="food_origin_country")
    Rule.required(on=models.CUSTDECLPARTY, columns=[models.CUSTDECLPARTY.EMAIL_ADDR], when=lambda row: row.DECL_O.STATUS_CD == 'SUBM' and row.DECL_O.AGENCY_CD == 'FOOD' and row.PARTY_TYPE_CD == 'IM', name="food_importer_email")

    # R13 STEEL
    Rule.required(on=models.CUSTDECLLINE, columns=[models.CUSTDECLLINE.HS_CD], when=lambda row: row.DECL_O.STATUS_CD == 'SUBM' and row.DECL_O.AGENCY_CD == 'STEEL', name="steel_hs_code")
    Rule.constraint(validate=models.CUSTDECL, as_condition=lambda row: row.STATUS_CD != 'SUBM' or row.AGENCY_CD != 'STEEL' or row.VENDOR_CNT > 0, error_msg="Declaration {row.SHIPMENT_NBR}: a STEEL declaration needs a vendor party", name="steel_vendor_required", collect=True)

    # R14 declared value within the tolerance (SysConfig.value_tolerance_pct, 10) of the line total
    Rule.constraint(validate=models.CUSTDECL, as_condition=lambda row: row.STATUS_CD != 'SUBM' or abs(D(row.DECLARED_VALUE_AMT) - D(row.LINE_TOTAL_AMT)) <= D(row.LINE_TOTAL_AMT) * D(models.SysConfig.current().value_tolerance_pct) / 100,
                    error_msg="Declaration {row.SHIPMENT_NBR}: declared value {row.DECLARED_VALUE_AMT} differs from the line total {row.LINE_TOTAL_AMT} by more than the tolerance", name="declared_value_matches_lines", collect=True)

    # R16 submit time, set on the change into SUBM
    Rule.formula(derive=models.CUSTDECL.SUBMIT_TMSTP, as_expression=lambda row: datetime.datetime.now(), when_condition=lambda row: row.STATUS_CD == 'SUBM')

    # R17 after the submit commits: the declaration to the authority (declare_out.json)
    Rule.after_flush_row_event(on_class=models.CUSTDECL, calling=kafka_producer.send_row_to_kafka, when_condition=lambda row: row.STATUS_CD == 'SUBM',
                               with_args={"topic": "declare_out", "mapper": declare_out}, name="declare_publish")
