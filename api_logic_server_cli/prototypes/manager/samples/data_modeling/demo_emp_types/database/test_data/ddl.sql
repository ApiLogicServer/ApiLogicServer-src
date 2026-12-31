ALTER TABLE sys_config ADD COLUMN max_hourly_weekly_salary NUMERIC(15,2) DEFAULT 5000;
ALTER TABLE sys_config ADD COLUMN military_stipend_per_year NUMERIC(15,2) DEFAULT 100;
CREATE TABLE department (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE, budget NUMERIC(15,2) NOT NULL DEFAULT 0, total_salary NUMERIC(15,2) DEFAULT 0);
CREATE TABLE labor_union (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE, dues_rate REAL NOT NULL DEFAULT 0);
CREATE TABLE employee (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    dept_id INTEGER NOT NULL REFERENCES department(id),
    type TEXT NOT NULL DEFAULT 'salaried',        -- salaried, hourly, commissioned
    salary NUMERIC(15,2) DEFAULT 0,               -- entered (salaried); derived (hourly, commissioned)
    hours_worked REAL,                            -- hourly only
    hourly_rate REAL,                             -- hourly only
    union_id INTEGER REFERENCES labor_union(id),  -- hourly only, optional
    union_dues NUMERIC(15,2) DEFAULT 0,           -- hourly only, derived
    base_salary NUMERIC(15,2),                    -- commissioned only
    commission_total NUMERIC(15,2) DEFAULT 0,     -- commissioned only, derived
    order_count INTEGER DEFAULT 0,                -- derived
    military TEXT NOT NULL DEFAULT 'no',          -- yes / no (second axis)
    branch TEXT,                                  -- military only
    rank TEXT,                                    -- military only
    service_years INTEGER,                        -- military only
    military_stipend NUMERIC(15,2) DEFAULT 0,     -- derived
    total_compensation NUMERIC(15,2) DEFAULT 0    -- derived
);
CREATE TABLE "order" (id INTEGER PRIMARY KEY AUTOINCREMENT, employee_id INTEGER NOT NULL REFERENCES employee(id), customer_name TEXT NOT NULL, amount NUMERIC(15,2) NOT NULL DEFAULT 0);
