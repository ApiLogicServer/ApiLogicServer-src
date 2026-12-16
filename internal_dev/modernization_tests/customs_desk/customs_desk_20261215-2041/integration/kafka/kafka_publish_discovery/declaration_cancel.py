"""
Feature: Cancel

**R19. Cancel.** Cancelling follows R8. When the declaration had been sent (it was SUBM, ACKD or HELD), a cancel
message goes to the authority: `message_formats/cancel_out.json`.

Declaration cancel mapper (Kafka topic declaration_cancel): a CUSTDECL and its lines, shaped as
cancel_out.json (docs/requirements/declaration_lifecycle/message_formats/).
"""
from integration.system.EaiPublishMapper import serialize_row

MSG_TYPE = "CANCEL"

SAMPLE = {"msgType": "CANCEL", "shipment": "SHP-77001", "port": "YVR", "value": 1500}
FIELD_EXCEPTIONS = {"shipment": "SHIPMENT_NBR", "port": "ENTRY_PORT_CD", "value": "DECLARED_VALUE_AMT"}

LINE_SAMPLE = {"hs": "8482.10", "qty": 10, "value": 1000}
LINE_EXCEPTIONS = {"hs": "HS_CD", "qty": "QTY", "value": "LINE_VALUE_AMT"}


def row_to_dict(row) -> dict:
    """Declaration cancel mapper: the declaration (shipment, port, declared value) and its lines (hs, qty, value), by example."""
    result = serialize_row(row, sample=SAMPLE, exceptions=FIELD_EXCEPTIONS)
    result["msgType"] = MSG_TYPE
    lines = sorted(row.CUSTDECLLINEList, key=lambda line: line.LINE_NBR or 0)
    result["lines"] = [serialize_row(line, sample=LINE_SAMPLE, exceptions=LINE_EXCEPTIONS) for line in lines]
    return result
