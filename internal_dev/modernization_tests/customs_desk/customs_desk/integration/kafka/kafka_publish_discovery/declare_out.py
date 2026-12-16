"""
Feature: Submit

declare_out mapper (Kafka topic declare_out): the declaration and its lines, in the shape of message_formats/declare_out.json.
"""
from integration.system.EaiPublishMapper import serialize_row

SAMPLE = {"msgType": "DECLARE", "shipment": "SHP-77001", "port": "YVR", "value": 1500}
FIELD_EXCEPTIONS = {"shipment": "SHIPMENT_NBR", "port": "ENTRY_PORT_CD", "value": "DECLARED_VALUE_AMT"}
LINE_SAMPLE = {"hs": "8482.10", "qty": 10, "value": 1000}
LINE_EXCEPTIONS = {"hs": "HS_CD", "qty": "QTY", "value": "LINE_VALUE_AMT"}


def row_to_dict(row) -> dict:
    """CUSTDECL mapper: the DECLARE message for the customs authority (header, then its lines in line-number order)."""
    payload = serialize_row(row, sample=SAMPLE, exceptions=FIELD_EXCEPTIONS)
    payload["msgType"] = "DECLARE"
    lines = sorted(row.CUSTDECLLINEList, key=lambda line: line.LINE_NBR or 0)
    payload["lines"] = [serialize_row(line, sample=LINE_SAMPLE, exceptions=LINE_EXCEPTIONS) for line in lines]
    return payload
