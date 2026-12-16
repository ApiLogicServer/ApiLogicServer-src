# Authority Response

Verbatim excerpt of docs/requirements/declaration_lifecycle/requirements.md (process declaration_lifecycle).
Logic: logic/logic_discovery/declaration_lifecycle/authority_response.py

## 6. Authority Response

Feature: Authority Response

**R18. Response.** Each response from the authority (`message_formats/authority_response_in.json`) is stored, and moves
the declaration: ACK to ACKD, REJ to REJD, HLD to HELD, REL to RELS. A release also sets the release date to the
response time. A response that is not an allowed transition (R8) is kept, the status does not change, and the activity
says it was ignored.
*Source:* `action/InsertAuthorityResponse.java` lines 9-17; `action/ApplyResponseStatus.java` lines 9-19; `util/DeclStatus.java` lines 19-20
