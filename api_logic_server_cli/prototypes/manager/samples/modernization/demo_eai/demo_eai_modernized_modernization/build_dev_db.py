"""Build or extend the demo_eai_modernized dev database for one process (extraction.md section 6).

    python demo_eai_modernized_modernization/build_dev_db.py <process> [--into <db>] [--legacy <legacy db>]

Reads the legacy schema from the legacy database itself (sqlite_master: the legacy system has no separate schema
definition), creates the process's tables (tables.yml) if absent with all columns, types, keys and defaults as in the
legacy, adds an index on every foreign key column, loads <process>/sample_data/*.csv into tables that were just
created, and ends with PRAGMA foreign_key_check. Idempotent: a second run for the same process changes nothing.
"""
import argparse
import csv
import re
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEGACY_DB = HERE.parent / "samples/modernization/projects/demo_eai_legacy/database/db.sqlite"


def read_tables(process):
    text = (HERE / process / "tables.yml").read_text()
    m = re.search(r"tables:\s*\[([^\]]*)\]", text)
    if not m:
        sys.exit(f"{process}/tables.yml: no 'tables: [...]' line")
    return [t.strip() for t in m.group(1).split(",") if t.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("process")
    ap.add_argument("--into", default=str(HERE / "demo_eai_modernized.sqlite"))
    ap.add_argument("--legacy", default=str(LEGACY_DB))
    args = ap.parse_args()

    legacy = sqlite3.connect(f"file:{args.legacy}?mode=ro", uri=True)
    db = sqlite3.connect(args.into)
    db.execute("PRAGMA foreign_keys = OFF")  # load parents and children in any order; checked at the end
    existing = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    created = []
    for table in read_tables(args.process):
        if table in existing:
            continue
        row = legacy.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone()
        if row is None:
            sys.exit(f"table {table} not in legacy database {args.legacy}")
        db.execute(row[0])
        for fk in legacy.execute(f'PRAGMA foreign_key_list("{table}")'):
            col = fk[3]
            db.execute(f'CREATE INDEX IF NOT EXISTS "ix_{table}_{col}" ON "{table}" ("{col}")')
        created.append(table)

    for table in created:
        path = HERE / args.process / "sample_data" / f"{table}.csv"
        if not path.exists():
            continue
        with open(path, newline="") as f:
            rows = list(csv.reader(f))
        header, data = rows[0], rows[1:]
        cols = ", ".join(f'"{c}"' for c in header)
        marks = ", ".join("?" for _ in header)
        db.executemany(f'INSERT INTO "{table}" ({cols}) VALUES ({marks})',
                       [[None if v == "" else v for v in r] for r in data])
    db.commit()

    problems = db.execute("PRAGMA foreign_key_check").fetchall()
    print(f"{args.into}: created {created or 'nothing (already present)'}")
    if problems:
        sys.exit(f"foreign_key_check failed: {problems}")
    print("foreign_key_check: ok")


if __name__ == "__main__":
    main()
