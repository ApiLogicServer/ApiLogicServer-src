"""Build the customs_desk dev database for one process (extraction.md section 6).

    python customs_desk_modernization/build_dev_db.py <process> [--into <db>] [--legacy-ddl <schema.sql>]

Reads the legacy Oracle DDL (legacy/db/schema.sql), translates the types to SQLite, keeps every column, key and default,
adds the foreign keys from requirements.md's relationships table (the legacy declares none), an index on each foreign
key column, loads <process>/sample_data/*.csv, and ends with PRAGMA foreign_key_check. Idempotent.
"""
import argparse, csv, re, sqlite3, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# the package is copied to the Manager root; the legacy stays in gold internal_dev (see run_*.txt)
LEGACY_DDL_DEFAULT = HERE / "legacy_schema.sql"

# requirements.md section 1, Relationships
FOREIGN_KEYS = {
    "CUST_DECL_LINE": ["FOREIGN KEY (DECL_OID) REFERENCES CUST_DECL (DECL_OID)"],
    "CUST_DECL_PARTY": ["FOREIGN KEY (DECL_OID) REFERENCES CUST_DECL (DECL_OID)"],
    "CUST_DECL_ACTIVITY": ["FOREIGN KEY (DECL_OID) REFERENCES CUST_DECL (DECL_OID)"],
    "AUTH_RESPONSE": ["FOREIGN KEY (DECL_OID) REFERENCES CUST_DECL (DECL_OID)"],
    "CUST_DECL": ["FOREIGN KEY (CLONED_FROM_OID) REFERENCES CUST_DECL (DECL_OID)",
                  "FOREIGN KEY (STATUS_LIST_NM, STATUS_CD) REFERENCES MASTER_CODE (LIST_NM, CODE_VAL)"],
}
TYPES = [(r"VARCHAR2\((\d+)\)", r"VARCHAR(\1)"), (r"NUMBER\((\d+),(\d+)\)", r"DECIMAL(\1,\2)"),
         (r"NUMBER\(\d+\)", "INTEGER"), (r"\bTIMESTAMP\b", "DATETIME")]


def legacy_tables(ddl_text):
    ddl_text = re.sub(r"--[^\n]*", "", ddl_text)
    return {m.group(1): m.group(2) for m in re.finditer(r"CREATE TABLE (\w+) \((.*?)\n\);", ddl_text, re.S)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("process")
    ap.add_argument("--into", default=str(HERE / "customs_desk.sqlite"))
    ap.add_argument("--legacy-ddl", default=str(LEGACY_DDL_DEFAULT))
    a = ap.parse_args()
    wanted = re.search(r"\[([^\]]*)\]", (HERE / a.process / "tables.yml").read_text()).group(1)
    wanted = [t.strip() for t in wanted.split(",") if t.strip()]
    ddl = legacy_tables(Path(a.legacy_ddl).read_text())
    db = sqlite3.connect(a.into)
    db.execute("PRAGMA foreign_keys = OFF")
    existing = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    created = []
    for t in wanted:
        if t in existing:
            continue
        body = ddl[t]
        for pat, rep in TYPES:
            body = re.sub(pat, rep, body)
        body = body.rstrip().rstrip(",")
        extra = FOREIGN_KEYS.get(t, [])
        if extra:
            body += ",\n    " + ",\n    ".join(extra)
        db.execute(f"CREATE TABLE {t} ({body}\n)")
        for fk in extra:
            cols = re.search(r"FOREIGN KEY \(([^)]*)\)", fk).group(1).replace(" ", "")
            db.execute(f"CREATE INDEX IF NOT EXISTS ix_{t}_{cols.replace(',', '_')} ON {t} ({cols})")
        created.append(t)
    for t in created:
        f = HERE / a.process / "sample_data" / f"{t}.csv"
        if f.exists():
            rows = list(csv.DictReader(f.open()))
            for r in rows:
                cols = [c for c, v in r.items() if v != ""]
                db.execute(f"INSERT INTO {t} ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})", [r[c] for c in cols])
    db.commit()
    bad = db.execute("PRAGMA foreign_key_check").fetchall()
    if bad:
        sys.exit(f"foreign_key_check failed: {bad}")
    print(f"{a.into}: created {created or 'nothing (already built)'}; foreign_key_check empty")


if __name__ == "__main__":
    main()
