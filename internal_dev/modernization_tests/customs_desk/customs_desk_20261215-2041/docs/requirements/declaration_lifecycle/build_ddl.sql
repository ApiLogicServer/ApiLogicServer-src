-- declaration_lifecycle build: DDL added by "implement requirements" (Phase 1, run once before any logic).
-- The package's foreign keys (requirements.md section 1) were already applied by build_dev_db.py,
-- and schema_changes.sql (sys_config) by the create script.

-- States (R8): the transitions are data. Like sys_config: configuration, not transactions.
CREATE TABLE IF NOT EXISTS sys_decl_status_state (
    name        VARCHAR(10) PRIMARY KEY,
    description VARCHAR(80)
);
CREATE TABLE IF NOT EXISTS sys_decl_status_transition (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    from_state  VARCHAR(10) REFERENCES sys_decl_status_state(name),   -- NULL: the initial state of a new row
    action      VARCHAR(20),                                         -- NULL: a change made by setting the state directly
    to_state    VARCHAR(10) NOT NULL REFERENCES sys_decl_status_state(name),
    condition   VARCHAR(20)                                          -- NULL, or the name of a routing condition
);
INSERT INTO sys_decl_status_state (name, description)
    SELECT CODE_VAL, CODE_DESC FROM MASTER_CODE WHERE LIST_NM = 'DECL_STATUS';
INSERT INTO sys_decl_status_transition (from_state, action, to_state, condition) VALUES
    (NULL,   NULL,          'DRFT', NULL),
    ('DRFT', 'submit',      'SUBM', NULL),
    ('REJD', 'submit',      'SUBM', NULL),
    ('TMOT', 'submit',      'SUBM', NULL),
    ('DRFT', 'cancel',      'CANC', NULL),
    ('REJD', 'cancel',      'CANC', NULL),
    ('TMOT', 'cancel',      'CANC', NULL),
    ('SUBM', 'acknowledge', 'ACKD', NULL),
    ('SUBM', 'reject',      'REJD', NULL),
    ('SUBM', 'hold',        'HELD', NULL),
    ('SUBM', 'release',     'RELS', NULL),
    ('SUBM', 'timeout',     'TMOT', 'overdue'),
    ('SUBM', 'cancel',      'CANC', NULL),
    ('ACKD', 'hold',        'HELD', NULL),
    ('ACKD', 'release',     'RELS', NULL),
    ('ACKD', 'reject',      'REJD', NULL),
    ('ACKD', 'cancel',      'CANC', NULL),
    ('HELD', 'release',     'RELS', NULL),
    ('HELD', 'reject',      'REJD', NULL),
    ('HELD', 'cancel',      'CANC', NULL);

-- Submit checks (R11-R13): counts of the declaration's lines and parties, so the checks are rules, not queries.
ALTER TABLE CUST_DECL ADD COLUMN PARTY_CNT INTEGER DEFAULT 0;
ALTER TABLE CUST_DECL ADD COLUMN IMPORTER_CNT INTEGER DEFAULT 0;
ALTER TABLE CUST_DECL ADD COLUMN VENDOR_CNT INTEGER DEFAULT 0;
ALTER TABLE CUST_DECL ADD COLUMN IMPORTER_ADDR_MISSING_CNT INTEGER DEFAULT 0;
ALTER TABLE CUST_DECL ADD COLUMN IMPORTER_EMAIL_MISSING_CNT INTEGER DEFAULT 0;
ALTER TABLE CUST_DECL ADD COLUMN LINE_NO_ORIGIN_CNT INTEGER DEFAULT 0;
ALTER TABLE CUST_DECL ADD COLUMN LINE_NO_HS_CNT INTEGER DEFAULT 0;

-- initialize the new counts for the rows already there (they match the Rule.count where= clauses)
UPDATE CUST_DECL SET
    PARTY_CNT = (SELECT COUNT(*) FROM CUST_DECL_PARTY p WHERE p.DECL_OID = CUST_DECL.DECL_OID),
    IMPORTER_CNT = (SELECT COUNT(*) FROM CUST_DECL_PARTY p WHERE p.DECL_OID = CUST_DECL.DECL_OID AND p.PARTY_TYPE_CD = 'IM'),
    VENDOR_CNT = (SELECT COUNT(*) FROM CUST_DECL_PARTY p WHERE p.DECL_OID = CUST_DECL.DECL_OID AND p.PARTY_TYPE_CD = 'VN'),
    IMPORTER_ADDR_MISSING_CNT = (SELECT COUNT(*) FROM CUST_DECL_PARTY p WHERE p.DECL_OID = CUST_DECL.DECL_OID AND p.PARTY_TYPE_CD = 'IM'
                                 AND p.CTRY_CD IN ('CA', 'US') AND (COALESCE(p.PROV_CD, '') = '' OR COALESCE(p.POSTAL_CD, '') = '')),
    IMPORTER_EMAIL_MISSING_CNT = (SELECT COUNT(*) FROM CUST_DECL_PARTY p WHERE p.DECL_OID = CUST_DECL.DECL_OID AND p.PARTY_TYPE_CD = 'IM'
                                  AND COALESCE(p.EMAIL_ADDR, '') = ''),
    LINE_NO_ORIGIN_CNT = (SELECT COUNT(*) FROM CUST_DECL_LINE l WHERE l.DECL_OID = CUST_DECL.DECL_OID AND COALESCE(l.ORIGIN_CTRY_CD, '') = ''),
    LINE_NO_HS_CNT = (SELECT COUNT(*) FROM CUST_DECL_LINE l WHERE l.DECL_OID = CUST_DECL.DECL_OID AND COALESCE(l.HS_CD, '') = '');

-- R18: the authority's responses arrive on Kafka; the raw message is kept first (2-message design, eai_subscribe.md)
CREATE TABLE IF NOT EXISTS authority_response_msg (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    received_at   DATETIME,
    payload       TEXT NOT NULL,
    is_processed  BOOLEAN DEFAULT 0,
    error_text    TEXT
);
