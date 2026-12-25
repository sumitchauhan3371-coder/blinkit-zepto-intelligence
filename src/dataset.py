"""Read the bundled study offline and regenerate its CSV exports on demand."""
import csv
from contextlib import closing
import json
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATABASE = (DATA / "basketwatch.sqlite").as_uri() + "?mode=ro"


def load():
    summary = json.loads((DATA / "dashboard.json").read_text(encoding="utf8"))
    with closing(sqlite3.connect(DATABASE, uri=True)) as db:
        db.row_factory = sqlite3.Row
        signals = [dict(row) for row in db.execute("SELECT * FROM signals ORDER BY rowid")]
    for row in signals:
        row["flag"] = bool(row["flag"])
    summary["signals"] = signals
    return summary


def tables():
    summary = load()
    yield "weekly", summary["weeks"]
    yield "signals", summary["signals"]
    with closing(sqlite3.connect(DATABASE, uri=True)) as db:
        db.row_factory = sqlite3.Row
        for name in ("brand_summary", "topic_gap"):
            yield name, [dict(row) for row in db.execute("SELECT * FROM " + name)]


def export(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for name, rows in tables():
        with (folder / f"{name}.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    export(ROOT / "exports")
