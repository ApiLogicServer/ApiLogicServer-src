# declaration_lifecycle: Test Plan

One row per rule (COVERAGE MATRIX, testing.md). Phase 1 (CRUD) for saves, Phase 2 for the actions
(`POST /api/CUSTDECL/<id>/submit`, `/cancel`), the authority response pipeline (`/consume_debug/authority_response`,
mode-aware) and the timeout scan (`POST /declaration_timeout_scan`). Every scenario creates its own declaration
(timestamped shipment number). Feature names = the requirements' `Feature:` lines.

| # | Rule | Scenarios planned | Scenario (close-out) |
|---|---|---|---|
| 1 | CUSTDECL.declaration_locked (R1) | accepted edit in DRFT; rejected edit in SUBM; rejected line delete in SUBM (header counts change); accepted edit after REJ (REJD) | Save the Form: A draft declaration is edited; A submitted declaration cannot be edited; A rejected declaration can be edited again |
| 2 | CUSTDECLLINE.line_locked (R1) | accepted add in DRFT; rejected change in SUBM | Declaration Totals: Line value, total and count on a new line; Save the Form: A line of a submitted declaration cannot be changed; A line of a submitted declaration cannot be deleted |
| 3 | CUSTDECLPARTY.party_locked (R1) | rejected change in SUBM | Save the Form: A party of a submitted declaration cannot be changed |
| 4 | CUSTDECL.PARTY_CNT (count) | create party; delete party; move party to another declaration | Save the Form: Party count follows parties added, deleted and moved |
| 5 | CUSTDECL.keep_stored_values (R2) | blank port / agency / remarks keep; declared value 0 keeps; a non-blank value replaces | Save the Form: A blank field keeps the stored value (incl. value 0); A filled field replaces the stored value |
| 6 | stamping LAST_UPDT_USER_ID / LAST_UPDT_TMSTP (R4) | set on save | Save the Form: A draft declaration is edited (LAST_UPDT_USER_ID) |
| 7 | CUSTDECLLINE.LINE_VALUE_AMT (formula) | change QTY; change UNIT_VALUE_AMT; missing value counts 0 | Declaration Totals: Line value follows quantity and unit value; A missing unit value counts as 0 |
| 8 | CUSTDECL.LINE_TOTAL_AMT (sum) | create line; change value; delete line; move line to another declaration | Declaration Totals: Line value, total and count on a new line; Line value follows quantity and unit value; Deleting a line adjusts the total and count; Moving a line adjusts both declarations |
| 9 | CUSTDECL.LINE_CNT (count) | create; delete; move | Declaration Totals: same four scenarios as row 8 |
| 10 | CUSTDECL.STATUS_CD_state (Rule.state, R8) | submit DRFT->SUBM; direct status change rejected; action not allowed in state rejected (submit from SUBM); cancel DRFT->CANC; final state RELS rejects cancel | Declaration Status: Submit moves Draft to Submitted; Setting the status directly is rejected; An action not allowed in the status is rejected; Cancel a draft; A released declaration is final |
| 11 | CUSTDECL.STATUS_DESC (copy, R9) | create (Draft); re-copied on status change (Submitted) | Declaration Status: A new declaration starts as Draft; Submit moves Draft to Submitted; Cancel a draft |
| 12 | CUSTDECL.record_activity (R10) | save, submit, copy, cancel, timeout each record a row with old/new status and user | Declaration Status: A new declaration starts as Draft (SAVE); Submit moves Draft to Submitted (SUBMIT); Cancel a draft (CANCEL); Copy and Timeout: Copy a declaration (COPY); A submitted declaration with no response times out (TIMEOUT); Authority Response: An acknowledgement ... (RESPONSE) |
| 13 | CUSTDECL.IMPORTER_CNT (count where IM) | enters (add importer); leaves (party type changed) | Submit: Importer count follows the party type |
| 14 | CUSTDECL.VENDOR_CNT (count where VN) | enters; leaves (delete) | Submit: Vendor count drops when the vendor is deleted; STEEL needs HS codes and a vendor |
| 15 | CUSTDECL.IMPORTER_ADDR_MISSING_CNT (count where) | enters (CA importer, no postal); leaves (postal added) | Submit: An importer in Canada needs a province and a postal code |
| 16 | CUSTDECL.IMPORTER_EMAIL_MISSING_CNT (count where) | enters; leaves (email added) | Submit: FOOD needs line origins and an importer email |
| 17 | CUSTDECL.LINE_NO_ORIGIN_CNT (count where) | enters; leaves (origin added) | Submit: FOOD needs line origins and an importer email |
| 18 | CUSTDECL.LINE_NO_HS_CNT (count where) | enters; leaves (HS code added) | Submit: STEEL needs HS codes and a vendor |
| 19 | CUSTDECL.submit_required (R11) | rejected: no port, no value; value 0 counts as missing | Submit: An empty declaration reports every problem at once; A declared value of 0 counts as missing |
| 20 | CUSTDECL.submit_has_lines / submit_has_importer (R11) | rejected (empty declaration) | Submit: An empty declaration reports every problem at once |
| 21 | CUSTDECL.submit_importer_address (R11) | rejected (CA importer, no postal); accepted once complete | Submit: An importer in Canada needs a province and a postal code |
| 22 | CUSTDECL.food_line_origin / food_importer_email (R12) | rejected; accepted when complete | Submit: FOOD needs line origins and an importer email |
| 23 | CUSTDECL.steel_line_hs_code / steel_has_vendor (R13) | rejected (no vendor, no HS); accepted when complete | Submit: STEEL needs HS codes and a vendor |
| 24 | CUSTDECL.declared_value_matches_lines (R14) | accepted at the boundary (10%); rejected over it (11%) | Submit: Declared value within 10 percent of the line total is accepted; Declared value more than 10 percent from the line total is rejected |
| 25 | collect (R15) | every failing check reported in one response | Submit: An empty declaration reports every problem at once; FOOD needs ...; STEEL needs ... |
| 26 | CUSTDECL.SUBMIT_TMSTP (formula when) + submit_time_by_submit | set on submit; PATCH of it rejected | Submit: A complete declaration is submitted and sent; The submit time is set only by Submit; Copy and Timeout: Copy a declaration (no submit time) |
| 27 | CUSTDECL.declare_publish (R17) | fires on submit; not on a draft save; not again on a later change (response) | Submit: A complete declaration is submitted and sent; A draft save sends nothing; A later change does not send again |
| 28 | AUTHRESPONSE.apply_response (R18) | ACK -> ACKD; REL -> RELS + release date; REJ -> REJD (editable again); response not allowed is kept and ignored | Authority Response: An acknowledgement moves ...; A release moves ...; A hold moves ...; A response that is not allowed is kept and ignored; Save the Form: A rejected declaration can be edited again |
| 29 | CUSTDECL.release_date_by_release | PATCH of RELEASE_DT rejected | Authority Response: The release date is set only by a release |
| 30 | AuthorityResponseMsg.authority_response_publish + subscribe pipeline | delivered (live or simulated, mode recorded); live only: a response for an unknown declaration leaves error_text | Authority Response: every scenario (mode recorded); A response for an unknown declaration is recorded with its error |
| 31 | CUSTDECL.cancel_publish (R19) | cancel from SUBM publishes; cancel from DRFT does not | Cancel: Cancelling a sent declaration sends a cancel message; Cancelling a draft sends nothing |
| 32 | CUSTDECL.copy_declaration (R20) | copy: DRFT, same agency/port/value/remarks, lines and parties, link, no submit time | Copy and Timeout: Copy a declaration |
| 33 | timeout transition [overdue] + scan (R21) | overdue SUBM -> TMOT by the scan; manual timeout before the timeout hours rejected | Copy and Timeout: A submitted declaration with no response times out; A timeout before the timeout hours is rejected |

NOT covered: 0 rows.
