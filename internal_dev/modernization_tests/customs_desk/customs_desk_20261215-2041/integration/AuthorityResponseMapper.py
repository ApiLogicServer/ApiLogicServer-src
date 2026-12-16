"""
Feature: Authority Response

**R18. Response.** Each response from the authority (`message_formats/authority_response_in.json`) is stored, and moves
the declaration: ACK to ACKD, REJ to REJD, HLD to HELD, REL to RELS. A release also sets the release date to the
response time. A response that is not an allowed transition (R8) is kept, the status does not change, and the activity
says it was ignored.

Authority response mapper (Kafka topic authority_response): one JSON response to one AUTHRESPONSE row.
"""
import json
from database import models
from integration.system.EaiSubscribeMapper import populate_row_from_dict

# Tier 2: the message's keys, by name, to the legacy columns
_EXCEPTIONS = {
    "declOid": "DECL_OID",
    "respCd": "RESP_CD",
    "msg": "RESP_MSG_TXT",
    "at": "RESP_TMSTP",
}


def parse(payload: str, exceptions: dict = None) -> tuple:
    """Authority response mapper: returns (AUTHRESPONSE row, []) - plain model rows; the message has no child array."""
    data = json.loads(payload)
    row = models.AUTHRESPONSE()
    populate_row_from_dict(row, data, exceptions=_EXCEPTIONS)
    return row, []
