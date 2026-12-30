"""Build and test the dbt models before replacing the standalone dashboard."""
import base64
import gzip
import json
import os
from pathlib import Path

import duckdb
from dbt.cli.main import dbtRunner


def read(db, sql):
    result = db.execute(sql)
    fields = [column[0] for column in result.description]
    return [dict(zip(fields, row)) for row in result.fetchall()]


def main():
    os.chdir(Path(__file__).resolve().parent)
    result = dbtRunner().invoke(["build", "--profiles-dir", ".", "--no-send-anonymous-usage-stats"])
    if not result.success:
        raise SystemExit(result.exception or "dbt checks failed. Dashboard unchanged.")

    with duckdb.connect("policy_match.duckdb") as db:
        rows = read(db, "select * from review order by len(flags) desc, id")
        unlinked = read(db, "select * from unlinked order by kind, src")

    if len(rows) != 25000:
        raise ValueError("Expected 25,000 policy terms in the sample.")
    if any("Past due" in r["flags"] and str(r["due"]) >= "2025-12-31" for r in rows):
        raise ValueError("Found a past-due flag before the payment deadline.")

    payload = json.dumps([rows, unlinked], default=str, separators=(",", ":"))
    encoded = base64.b64encode(gzip.compress(payload.encode(), mtime=0)).decode()
    template = Path("template.html").read_text(encoding="utf-8")
    Path("index.html").write_text(template.replace("__DATA__", encoded), encoding="utf-8")
    print(f"{len(rows):,} terms, {sum(bool(r['flags']) for r in rows):,} flagged, "
          f"{len(unlinked):,} unlinked entries")


if __name__ == "__main__":
    main()
