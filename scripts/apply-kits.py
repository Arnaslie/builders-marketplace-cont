"""Assign shared tool kits (contract/kits.json) to every project fixture and drop the lines they replace.

Run from anywhere, as often as you like (the result only depends on the table and the kits):

    python3 -I scripts/apply-kits.py

For each contract/fixtures/*.json it
- writes "kits": [...] (just before "materials"), chosen from the EXTRA_KITS table;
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


# Fixture file stem -> the kits beyond shop-basics (which every project gets). Chosen per project
# from what its steps actually do; a keyword match on "level", "sand" or "fire" got too many wrong.
P, F, W, H = "power-tool-safety", "finishing", "wall-mounting", "hot-work-safety"
EXTRA_KITS: dict[str, set[str]] = {
    "adirondack-chair": {P, F},
    "bat-house": {P, F, W},
    "birdhouse-kit-for-two": {P, F},
    "brick-barbecue": {P},
    "canvas-and-leather-tote": set(),
    "cedar-gate": {P, F},
    "cedar-planter-boxes": {P, F},
    "cedar-raised-garden-bed": {P},
    "chair": {P, F},
    "chicken-coop-for-four": {P, F},
    "closet-wardrobe-rack": {P, W},
    "cob-pizza-oven": {P},
    "compost-bin-with-lid": {P},
    "concrete-kitchen-countertop": {P, F, W},
    "concrete-planter-trio": {P, F},
    "concrete-side-table": {P, F},
    "corner-workbench": {P, F},
    "dog-food-stand": {P, F},
    "doorway-pull-up-bar-rig": {P, F, W},
    "edison-pendant-lamp": {W},
    "end-grain-cutting-board": {P, F},
    "flagstone-garden-path": {P},
    "floating-nightstand": {P, F, W},
    "floating-shelves": {P, F, W},
    "floating-wall-shelf": {P, F, W},
    "forged-bottle-opener": {P, H},
    "garage-pegboard-wall": {P, F, W},
    "garden-storage-bench": {P, F},
    "greenhouse-from-old-windows": {P, F},
    "hand-forged-wall-hooks": {P, F, W, H},
    "hand-stitched-leather-wallet": {F},
    "headboard-with-reading-lights": {P, F, W},
    "kids-chalk-table": {P, F},
    "kids-step-stool": {P, F},
    "knife": {P, F, H},
    "leather-tool-roll": {F},
    "live-edge-coffee-table": {P, F},
    "magnetic-spice-rack": {F},
    "pallet-wall-planter": {P, F, W},
    "parallettes-pair": {F},
    "pegboard-tool-rack": {P, W},
    "pipe-desk-lamp": {F},
    "platform-bed-frame": {P, F},
    "plyometric-jump-box": {P, F},
    "plywood-bookcase": {P, F, W},
    "potting-bench": {P, F},
    "rain-barrel-collection-system": set(),
    "rocket-stove": {P, F, H},
    "rolling-welding-cart": {P, F, H},
    "sandbag-training-set": set(),
    "shoe-rack-bench": {P, F},
    "shoe-shelf": {P, F},
    "soil-moisture-monitor": set(),
    "solar-shed-lighting-kit": {P, W},
    "squat-rack": {P},
    "steel-coat-rack": {P, F, H},
    "steel-pipe-bookshelf": {P, F, W},
    "steel-plant-stand": {P, F, H},
    "tomato-cages": set(),
    "weight-plate-tree": {P, F, H},
    "welded-fire-pit-ring": {P, F, H},
    "wine-rack-wall-unit": {P, F, W},
    "workbench-with-front-vise": {P, F},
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


def assign(stem: str, registry: dict) -> list[str]:
    wanted = {"shop-basics"} | EXTRA_KITS[stem]
    return [kit for kit in registry if kit in wanted]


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
    unknown = set().union(*EXTRA_KITS.values()) - set(registry)
    if unknown:
        sys.exit(f"EXTRA_KITS names kits missing from {KITS}: {sorted(unknown)}")
    items = {item["id"] for kit in registry.values() for item in kit["items"]}
    if set(REPLACES) != items:
        sys.exit(f"REPLACES must name every kit item exactly once; differs by {sorted(set(REPLACES) ^ items)}")

    paths = sorted(FIXTURES.glob("*.json"))
    stems = {p.stem for p in paths}
    if stems != set(EXTRA_KITS):
        sys.exit(f"EXTRA_KITS must list every fixture exactly once; differs by {sorted(stems ^ set(EXTRA_KITS))}")

    removed: dict[str, list[str]] = {}
    rows = []
    for path in paths:
        project, ascii_only = read(path)
        kits = assign(path.stem, registry)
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
