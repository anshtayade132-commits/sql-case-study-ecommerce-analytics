"""Run every query in queries/ against data/shopkart.db and save results to outputs/*.csv.

Usage (from the repo root):  python scripts/run_queries.py
Add --print to also show each result in the terminal.
"""
import csv
import glob
import os
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "data", "shopkart.db")
OUT = os.path.join(ROOT, "outputs")
os.makedirs(OUT, exist_ok=True)


def header_field(sql, key):
    for line in sql.splitlines():
        if line.startswith(f"-- {key}:"):
            return line.split(":", 1)[1].strip()
    return ""


def main():
    show = "--print" in sys.argv
    con = sqlite3.connect(DB)
    for path in sorted(glob.glob(os.path.join(ROOT, "queries", "*.sql"))):
        name = os.path.splitext(os.path.basename(path))[0]
        sql = open(path).read()
        cur = con.execute(sql)
        cols = [c[0] for c in cur.description]
        rows = cur.fetchall()
        with open(os.path.join(OUT, f"{name}.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(cols)
            w.writerows(rows)
        print(f"{name}: {len(rows)} rows")
        if show:
            print("  " + " | ".join(cols))
            for r in rows:
                print("  " + " | ".join("" if v is None else str(v) for v in r))
            print()
    con.close()


if __name__ == "__main__":
    main()
