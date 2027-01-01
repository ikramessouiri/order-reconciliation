"""Compare order exports and measure changes in delivery performance."""
import csv
import sqlite3
import sys
from pathlib import Path
from work.compare import compare, validate_orders

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / "data" / name).open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def impact(source, received):
    validate_orders(source, received)
    query = (ROOT / "work/impact.sql").read_text(encoding="utf-8")
    if not any(line.strip() and not line.strip().startswith("--") for line in query.splitlines()):
        raise ValueError("No executable query found in work/impact.sql.")
    db = sqlite3.connect(":memory:")
    try:
        for table, rows in [("source_orders", source), ("received_orders", received)]:
            db.execute(f"""CREATE TABLE {table} (
                OrderID TEXT PRIMARY KEY, Region TEXT, ProductID TEXT,
                PromisedDate TEXT, DeliveryDate TEXT, OrderedQty INTEGER, DeliveredQty INTEGER)""")
            db.executemany(f"""INSERT INTO {table} VALUES
                (:OrderID,:Region,:ProductID,:PromisedDate,:DeliveryDate,:OrderedQty,:DeliveredQty)""", rows)
        return db.execute(query).fetchall()
    finally:
        db.close()


if __name__ == "__main__":
    a, b = read("source.csv"), read("received.csv")
    if sys.argv[1:] == ["info"]:
        for name, rows in [("Source", a), ("Received", b)]:
            print(name, len(rows), "orders,", sum(int(r["DeliveredQty"]) for r in rows), "units delivered")
        print("First source record:", a[0])
    elif sys.argv[1:] in (["python"], ["sql"]):
        mode = sys.argv[1]
        try:
            if mode == "python":
                header = ["OrderID", "field", "before", "after"]
                result = compare(a, b)
            else:
                header = ["OrderID", "source_ok", "received_ok"]
                result = impact(a, b)
        except (ValueError, sqlite3.Error, OSError) as error:
            raise SystemExit(str(error))
        path = ROOT / (mode + "_results.csv")
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(header)
            writer.writerows(sorted(result))
        print(len(result), "rows saved to", path.name)
    else:
        raise SystemExit("Usage: python run.py {info|python|sql}")
