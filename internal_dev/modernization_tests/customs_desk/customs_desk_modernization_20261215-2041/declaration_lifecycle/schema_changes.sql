-- declaration_lifecycle: additions only (extraction.md section 6)
CREATE TABLE IF NOT EXISTS sys_config (
    id                   INTEGER PRIMARY KEY,
    name                 VARCHAR(40),
    notes                VARCHAR(200),
    timeout_hours        INTEGER DEFAULT 4,
    value_tolerance_pct  DECIMAL(5,2) DEFAULT 10,
    default_user_id      VARCHAR(20) DEFAULT 'SYSTEM'
);
INSERT INTO sys_config (id, name, notes, timeout_hours, value_tolerance_pct, default_user_id)
    SELECT 1, 'default', 'declaration_lifecycle constants (requirements.md section 9)', 4, 10, 'SYSTEM'
    WHERE NOT EXISTS (SELECT 1 FROM sys_config WHERE id = 1);
