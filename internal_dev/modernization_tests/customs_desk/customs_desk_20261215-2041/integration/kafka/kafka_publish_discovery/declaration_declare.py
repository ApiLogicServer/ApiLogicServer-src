"""
Feature: Submit

**R17. Send to the customs authority.** After a submit commits, the declaration is sent to the authority:
`message_formats/declare_out.json`.

Declaration declare mapper (Kafka topic declaration_declare): a CUSTDECL and its lines, shaped as
declare_out.json (docs/requirements/declaration_lifecycle/message_formats/).
"""
from integration.system.EaiPublishMapper import serialize_row

MSG_TYPE = "DECLARE"

SAMPLE = {"msgType": "DECLARE", "shipment": "SHP-77001", "port": "YVR", "value": 1500}
FIELD_EXCEPTIONS = {"shipment": "SHIPMENT_NBR", "port": "ENTRY_PORT_CD", "value": "DECLARED_VALUE_AMT"}

LINE_SAMPLE = {"hs": "8482.10", "qty": 10, "value": 1000}
LINE_EXCEPTIONS = {"hs": "HS_CD", "qty": "QTY", "value": "LINE_VALUE_AMT"}


def row_to_dict(row) -> dict:
    """Declaration declare mapper: the declaration (shipment, port, declared value) and its lines (hs, qty, value), by example."""
    result = serialize_row(row, sample=SAMPLE, exceptions=FIELD_EXCEPTIONS)
    result["msgType"] = MSG_TYPE
    lines = sorted(row.CUSTDECLLINEList, key=lambda line: line.LINE_NBR or 0)
    result["lines"] = [serialize_row(line, sample=LINE_SAMPLE, exceptions=LINE_EXCEPTIONS) for line in lines]
    return result
