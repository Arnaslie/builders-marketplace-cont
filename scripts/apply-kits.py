"""Assign shared tool kits (contract/kits.json) to every project fixture and drop the lines they replace.

Run from anywhere, as often as you like (the result only depends on the steps and the kits):

    python3 -I scripts/apply-kits.py

For each contract/fixtures/*.json it
- writes "kits": [...] (just before "materials"), chosen from keywords in the project's steps;
- removes the project's own lines that duplicate an item of an assigned kit, and the same line
  ids from contract/prices.json and contract/channel3-queries.json;
- prints one row per project: slug, kits assigned, lines removed.
"""

import json
import re
import sys
from pathlib import Path

CONTRACT = Path(__file__).resolve().parents[1] / "contract"
FIXTURES = CONTRACT / "fixtures"
KITS = CONTRACT / "kits.json"
PRICES = CONTRACT / "prices.json"
QUERIES = CONTRACT / "channel3-queries.json"


def words(*forms: str) -> re.Pattern[str]:
    return re.compile(r"\b(?:" + "|".join(forms) + r")\b", re.IGNORECASE)


# Kit id -> the step keywords that call for it (None: every project). Order is the kits' order on a project.
TRIGGERS: dict[str, re.Pattern[str] | None] = {
    "shop-basics": None,
    "power-tool-safety": words(
        r"saws?", "sawing", "sawn", r"sand(?:s|ed|ing|er|ers)?", r"grind(?:s|ing|er|ers)?", r"rout(?:er|ers|ing|ed)",
        r"plan(?:e|es|ed|ing)", r"drill(?:s|ed|ing)?", r"cuts?", "cutting",
    ),
    "finishing": words(
        r"sand(?:s|ed|ing)?", r"stain(?:s|ed|ing)?", r"seal(?:s|ed|ing|er)?", "polyurethane", "poly",
        r"oil(?:s|ed|ing)?", r"paint(?:s|ed|ing)?", "lacquer", "varnish", r"finish(?:es|ed|ing)?(?!\s+nails?\b)",
    ),
    "wall-mounting": words(r"studs?", r"joists?", r"wall cleats?", r"mount\w*\b.*\bwall", "to the wall", r"levels?"),
    "hot-work-safety": words(
        r"weld(?:s|ed|ing|er)?", r"forg(?:e|es|ed|ing)", r"torch(?:es)?", r"quench(?:es|ed|ing)?",
        r"grind(?:s|ing|er|ers)?", r"temper(?:s|ed|ing)?", "fire",
    ),
}

# Sewing, leather and electronics builds: their "cut" and "drill" steps are scissors and a hand drill.
NO_POWER_TOOLS = {
    "canvas-and-leather-tote", "hand-stitched-leather-wallet", "leather-tool-roll",
    "edison-pendant-lamp", "soil-moisture-monitor", "sandbag-training-set",
}

# Kit item id -> the own-line names it replaces. Conservative: a specialised variant stays.
REPLACES: dict[str, re.Pattern[str]] = {
    "tape-measure": re.compile(r"^(?:\d+ ft )?tape measure$", re.I),
    "carpenter-pencils": re.compile(r"^carpenter'?s? pencils?\b", re.I),
    "speed-square": re.compile(r"^(?:7 in )?(?:aluminum )?speed square$", re.I),
    "safety-glasses": re.compile(r"^(?:clear |ansi z87\.1 clear )?safety glasses$", re.I),  # not youth sizes
    "hearing-protection": re.compile(r"^earmuff hearing protection$", re.I),
    "dust-masks": re.compile(r"^N95 (?:disposable )?(?:respirators?|dust masks?), 10 pack$", re.I),
    "sandpaper-assortment": re.compile(r"^(?=.*\bassort)(?!.*\bwet\b).*\bsand(?:paper|ing) sheets\b", re.I),
    "paint-brush": re.compile(r"^2 in (?:angled |synthetic )?paint brush$", re.I),
    "lint-free-rags": re.compile(r"\b(?:lint-free|cotton|shop) rags\b", re.I),
    "stud-finder": re.compile(r"^(?:electronic )?stud finder$", re.I),
    "level": re.compile(r"^(?:24 in )?(?:aluminum |aluminium )?(?:box )?level$", re.I),  # longer levels stay
    "drill-bit-set": re.compile(r"^(?:twist )?drill bit set\b", re.I),  # not cobalt, step, spade or Forstner
    "fire-extinguisher": re.compile(r"^ABC dry chemical fire extinguisher\b", re.I),
    "face-shield": re.compile(r"^clear (?:full )?face shield$", re.I),
    "soapstone-marker": re.compile(r"\bsoapstone\b", re.I),
    "wire-brush": re.compile(r"^(?:stiff )?steel wire (?:scratch )?brush$", re.I),
}


def read(path: Path) -> tuple[dict, bool]:
    """The JSON and whether it was written with ensure_ascii, so a rewrite keeps its bytes."""
    text = path.read_text(encoding="utf-8")
    data = json.loads(text)
    ascii_only = json.dumps(data, indent=2, ensure_ascii=True) + "\n" == text
    return data, ascii_only


def write(path: Path, data: dict, ascii_only: bool) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=ascii_only) + "\n", encoding="utf-8")


def assign(project: dict) -> list[str]:
    steps = "\n".join(project["steps"])
    return [
        kit
        for kit, pattern in TRIGGERS.items()
        if (pattern is None or pattern.search(steps))
        and not (kit == "power-tool-safety" and project["slug"] in NO_POWER_TOOLS)
    ]


def with_kits(project: dict, kits: list[str], keep: list[dict]) -> dict:
    out = {}
    for key, value in project.items():
        if key == "kits":
            continue
        if key == "materials":
            out["kits"] = kits
            value = keep
        out[key] = value
    return out


def main() -> int:
    registry, _ = read(KITS)
    if set(TRIGGERS) != set(registry):
        sys.exit(f"TRIGGERS {sorted(TRIGGERS)} must name exactly the kits in {KITS}: {sorted(registry)}")
    items = {item["id"] for kit in registry.values() for item in kit["items"]}
    if set(REPLACES) != items:
        sys.exit(f"REPLACES must name every kit item exactly once; differs by {sorted(set(REPLACES) ^ items)}")

    paths = sorted(FIXTURES.glob("*.json"))
    slugs = {json.loads(p.read_text())["slug"] for p in paths}
    if NO_POWER_TOOLS - slugs:
        sys.exit(f"NO_POWER_TOOLS names unknown slugs: {sorted(NO_POWER_TOOLS - slugs)}")

    removed: dict[str, list[str]] = {}
    rows = []
    for path in paths:
        project, ascii_only = read(path)
        kits = assign(project)
        patterns = [REPLACES[item["id"]] for kit in kits for item in registry[kit]["items"]]
        drop = [line for line in project["materials"] if any(p.search(line["name"]) for p in patterns)]
        keep = [line for line in project["materials"] if line not in drop]
        write(path, with_kits(project, kits, keep), ascii_only)
        removed[project["id"]] = [line["id"] for line in drop]
        rows.append((project["slug"], kits, [f"{line['id']} ({line['name']})" for line in drop], len(keep)))

    prices, prices_ascii = read(PRICES)
    for table in ("projects", "misses"):
        for project_id, line_ids in removed.items():
            for line_id in line_ids:
                prices.get(table, {}).get(project_id, {}).pop(line_id, None)
    write(PRICES, prices, prices_ascii)

    queries, queries_ascii = read(QUERIES)
    for line_ids in removed.values():
        for line_id in line_ids:
            queries.pop(line_id, None)
    write(QUERIES, queries, queries_ascii)

    print(f"{'slug':<32} {'own lines':>9}  {'kits':<62} lines removed")
    for slug, kits, dropped, own in rows:
        print(f"{slug:<32} {own:>9}  {', '.join(kits):<62} {'; '.join(dropped) or '-'}")
    print(f"\n{sum(len(v) for v in removed.values())} line(s) removed from {sum(1 for v in removed.values() if v)} project(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
