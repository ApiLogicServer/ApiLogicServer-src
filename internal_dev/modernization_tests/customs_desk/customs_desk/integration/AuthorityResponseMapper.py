"""
Feature: Authority Response

**R18. Response.** Each response from the authority (`message_formats/authority_response_in.json`) is stored, and moves
the declaration: ACK to ACKD, REJ to REJD, HLD to HELD, REL to RELS. A release also sets the release date to the
response time. A response that is not an allowed transition (R8) is kept, the status does not change, and the activity
says it was ignored.

AuthorityResponse mapper (Kafka topic authority_response_in): the response message to an AUTH_RESPONSE row.
"""
import json
import datetime
from database import models
from integration.system.EaiSubscribeMapper import populate_row_from_dict

# Exceptions: None = skip, str = the model column
_PARENT_EXCEPTIONS = {"declOid": "DECL_OID", "respCd": "RESP_CD", "msg": "RESP_MSG_TXT", "at": None}


def parse(payload: str, exceptions: dict = None) -> tuple:
    """AuthorityResponse mapper: returns (AUTHRESPONSE row, []), the response time parsed to a datetime."""
    data = json.loads(payload)
    row = models.AUTHRESPONSE()
    populate_row_from_dict(row, data, exceptions=_PARENT_EXCEPTIONS)
    if data.get("at"):
        row.RESP_TMSTP = datetime.datetime.fromisoformat(str(data["at"]).replace("T", " "))
    return row, []
