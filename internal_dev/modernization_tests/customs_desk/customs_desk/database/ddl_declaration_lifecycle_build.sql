-- declaration_lifecycle build: schema additions made by "implement reqs" (Phase 1), beyond schema_changes.sql.
-- See docs/requirements/declaration_lifecycle/ad-libs.md (Pre-Coding Analysis, DDL change list).

-- R8: States pattern. MASTER_CODE (list DECL_STATUS) is the state table; the transitions are rows.
CREATE TABLE IF NOT EXISTS sys_decl_status_transition (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    from_state  VARCHAR(10),            -- NULL: the initial state of a new declaration
    action      VARCHAR(20),            -- the button / message that requests it
    to_state    VARCHAR(10) NOT NULL,
    condition   VARCHAR(40)
);
INSERT INTO sys_decl_status_transition (from_state, action, to_state) VALUES
    (NULL,   NULL,      'DRFT'),
    ('DRFT', 'submit',  'SUBM'), ('REJD', 'submit',  'SUBM'), ('TMOT', 'submit',  'SUBM'),
    ('DRFT', 'cancel',  'CANC'), ('REJD', 'cancel',  'CANC'), ('TMOT', 'cancel',  'CANC'),
    ('SUBM', 'ack',     'ACKD'), ('SUBM', 'reject',  'REJD'), ('SUBM', 'hold',    'HELD'),
    ('SUBM', 'release', 'RELS'), ('SUBM', 'timeout', 'TMOT'), ('SUBM', 'cancel',  'CANC'),
    ('ACKD', 'hold',    'HELD'), ('ACKD', 'release', 'RELS'), ('ACKD', 'reject',  'REJD'), ('ACKD', 'cancel', 'CANC'),
    ('HELD', 'release', 'RELS'), ('HELD', 'reject',  'REJD'), ('HELD', 'cancel',  'CANC');

-- R11, R13: existence checks on parties (Rule.count), read by the submit constraints
ALTER TABLE CUST_DECL ADD COLUMN IMPORTER_CNT INTEGER DEFAULT 0;
ALTER TABLE CUST_DECL ADD COLUMN VENDOR_CNT INTEGER DEFAULT 0;
UPDATE CUST_DECL SET IMPORTER_CNT = (SELECT COUNT(*) FROM CUST_DECL_PARTY p WHERE p.DECL_OID = CUST_DECL.DECL_OID AND p.PARTY_TYPE_CD = 'IM'),
                     VENDOR_CNT   = (SELECT COUNT(*) FROM CUST_DECL_PARTY p WHERE p.DECL_OID = CUST_DECL.DECL_OID AND p.PARTY_TYPE_CD = 'VN');

-- R18: EAI consume, 2-message design: the raw inbound authority response, before it is parsed into AUTH_RESPONSE
CREATE TABLE IF NOT EXISTS authority_response_msg (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    received_at   DATETIME,
    payload       TEXT NOT NULL,
    is_processed  BOOLEAN DEFAULT 0,
    error_text    TEXT
);
