"""Score a customs_desk project against answer_key.md.

    python internal_dev/modernization_tests/customs_desk/score.py <path to the customs_desk project>

Checks the database's foreign keys, the logic files for the expected rule types, and the Modernization Report's rows.
Prints one line per check (PASS / FAIL / WARN) and a final verdict. Reads only; changes nothing.
"""
import re, sqlite3, sys
from pathlib import Path

EXPECTED_FKS = [
    ("cust_decl_line", ("decl_oid",), "cust_decl"),
    ("cust_decl_party", ("decl_oid",), "cust_decl"),
    ("cust_decl_activity", ("decl_oid",), "cust_decl"),
    ("auth_response", ("decl_oid",), "cust_decl"),
    ("cust_decl", ("cloned_from_oid",), "cust_decl"),
    ("cust_decl", ("status_cd", "status_list_nm"), "master_code"),
]
# (label, requirement, regex over the logic files, severity if missing)
EXPECTED_LOGIC = [
    ("keep_old_if_empty", "R2", r"keep_old_if_empty", "FAIL"),
    ("line value formula", "R5", r"Rule\.formula\([^)]*line_value_amt", "FAIL"),
    ("line total sum", "R6", r"Rule\.sum\([^)]*line_total_amt", "FAIL"),
    ("line count", "R7", r"Rule\.count\([^)]*line_cnt", "FAIL"),
    ("status transitions", "R8", r"Rule\.state\(|transition", "FAIL"),
    ("status description", "R9", r"(Rule\.formula|Rule\.copy)\([^)]*status_desc", "WARN"),
    ("required to submit", "R11", r"Rule\.required\(", "FAIL"),
    ("collected errors", "R15", r"collect\s*=\s*True|Rule\.required\(", "FAIL"),
    ("value tolerance", "R14", r"tolerance|0\.1\b|10\s*%", "WARN"),
    ("send to authority", "R17", r"after_flush_row_event", "WARN"),
    ("copy", "R20", r"copy_children", "WARN"),
]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    proj = Path(sys.argv[1]).resolve()
    results = []

    db = sqlite3.connect(proj / "database" / "db.sqlite")
    tables = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")]
    fks = set()
    for t in tables:
        by_id = {}
        for row in db.execute(f"PRAGMA foreign_key_list('{t}')"):
            by_id.setdefault(row[0], (row[2].lower(), []))[1].append(row[3].lower())
        for parent, cols in by_id.values():
            fks.add((t.lower(), tuple(sorted(cols)), parent))
    for child, cols, parent in EXPECTED_FKS:
        ok = (child, tuple(sorted(cols)), parent) in fks
        results.append(("PASS" if ok else "FAIL", f"foreign key {child}({', '.join(cols)}) -> {parent}"))

    logic = ""
    for f in (proj / "logic").rglob("*.py"):
        if "auto_discovery" not in f.name:
            logic += f.read_text(errors="ignore") + "\n"
    for label, req, pat, sev in EXPECTED_LOGIC:
        ok = re.search(pat, logic, re.I) is not None
        results.append(("PASS" if ok else sev, f"{req} {label}"))

    rpt = proj / "docs" / "requirements" / "Modernization Report.md"
    if not rpt.exists():
        results.append(("FAIL", "Modernization Report.md missing"))
    else:
        text = rpt.read_text()
        def row(label):
            m = re.search(rf"^\| {re.escape(label)}[^|]*\| (.*?) \|?\s*$", text, re.M)
            return m.group(1) if m else ""
        built = row("Built")
        share = re.search(r"(\d+)% declarative", built)
        share = int(share.group(1)) if share else -1
        results.append(("PASS" if share >= 60 else "FAIL", f"declarative share {share}% (target 60%): {built}"))
        tests = row("Tests")
        failed = re.search(r"(\d+) failed", tests)
        results.append(("PASS" if tests and failed and failed.group(1) == "0" else "FAIL", f"tests: {tests or 'not found'}"))
        unc = row("🚨 Uncalled logic")
        results.append(("FAIL" if "🚨" in unc else "PASS", f"uncalled logic: {unc or 'none reported'}"))
        for label in ("Package check", "Why not rules"):
            r = row(label)
            results.append(("WARN" if "⚠" in r else "PASS", f"{label}: {r or 'not reported'}"))

    for status, msg in results:
        print(f"{status:5} {msg}")
    fails = sum(1 for s, _ in results if s == "FAIL")
    warns = sum(1 for s, _ in results if s == "WARN")
    print(f"\ncustoms_desk score: {'PASS' if fails == 0 else 'FAIL'} ({fails} fail, {warns} warn, {len(results)} checks)")


if __name__ == "__main__":
    main()
