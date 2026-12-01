"""Keep contract/channel3-queries.json in step with the fixtures' material lines.

    python3 -I scripts/sync-queries.py          # write
    python3 -I scripts/sync-queries.py --check  # exit 1 if a write is needed

A line with no query gets its own name as the search phrase; a query whose line is gone is
dropped. Existing queries are never rewritten, so a hand-tuned phrase survives. Run it after
adding or removing material lines; the price cache script refuses to plan a line with no query.
"""

import json
import sys
from pathlib import Path

CONTRACT = Path(__file__).resolve().parents[1] / "contract"
QUERIES = CONTRACT / "channel3-queries.json"


def synced(queries: dict[str, str], lines: dict[str, str]) -> dict[str, str]:
    about = {"_about": queries["_about"]} if "_about" in queries else {}
    kept = {line_id: query for line_id, query in queries.items() if line_id in lines}
    added = {line_id: name for line_id, name in lines.items() if line_id not in kept}
    return about | kept | added


def main() -> int:
    lines = {
        line["id"]: line["name"]
        for path in sorted((CONTRACT / "fixtures").glob("*.json"))
        for line in json.loads(path.read_text(encoding="utf-8"))["materials"]
    }
    text = QUERIES.read_text(encoding="utf-8")
    queries = json.loads(text)
    ascii_only = json.dumps(queries, indent=2, ensure_ascii=True) + "\n" == text
    out = synced(queries, lines)
    added = sorted(set(out) - set(queries))
    dropped = sorted(set(queries) - set(out))
    if "--check" in sys.argv[1:]:
        if added or dropped:
            print(f"channel3-queries.json is out of date: {len(added)} missing, {len(dropped)} stale; "
                  "run python3 -I scripts/sync-queries.py", file=sys.stderr)
            return 1
        return 0
    QUERIES.write_text(json.dumps(out, indent=2, ensure_ascii=ascii_only) + "\n", encoding="utf-8")
    print(f"added {len(added)} query(ies), dropped {len(dropped)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
