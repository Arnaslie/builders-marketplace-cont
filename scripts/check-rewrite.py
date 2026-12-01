"""Guard a rewrite of project instructions: run before committing any fixture change.

    python3 -I scripts/check-rewrite.py                    # every project, against HEAD
    python3 -I scripts/check-rewrite.py chair knife        # only these fixture stems
    python3 -I scripts/check-rewrite.py --base main        # line ids compared with another ref

Per project it reports
- a tool a step uses that is neither a material line nor an item of one of the project's kits
  (TOOLS below: a step pattern and the list pattern that satisfies it);
- a material line id present at --base but gone now (old cart links carry line ids);
- an own line that duplicates an item of an assigned kit (rerun scripts/apply-kits.py);
and, once for the catalogue, channel3-queries.json out of step (run scripts/sync-queries.py).
Exit 1 if anything is reported.
"""

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "contract"
FIXTURES = CONTRACT / "fixtures"


def _rx(pattern: str) -> re.Pattern[str]:
    return re.compile(pattern, re.I)


# Tool -> (what in a step means the tool is used, what on the list provides it). Patterns are
# narrow on purpose: a false alarm here blocks a rewrite, so prefer missing a vague mention.
TOOLS: dict[str, tuple[re.Pattern[str], re.Pattern[str]]] = {
    "table saw": (_rx(r"\btable saw\b"), _rx(r"\btable saw\b")),
    "circular saw": (_rx(r"\bcircular saw\b"), _rx(r"\bcircular saw\b")),
    "miter saw": (_rx(r"\b(?:compound )?mitre? saw\b|\bchop saw\b"), _rx(r"\bmitre? saw\b|\bchop saw\b")),
    "jigsaw": (_rx(r"\bjig ?saw\b"), _rx(r"\bjig ?saw\b")),
    "hacksaw": (_rx(r"\bhack ?saw\b"), _rx(r"\bhack ?saw\b")),
    "hand saw": (_rx(r"\b(?:hand|pull|japanese|dozuki|ryoba|back) ?saw\b"), _rx(r"\b(?:hand|pull|japanese|dozuki|ryoba|back) ?saw\b")),
    "band saw": (_rx(r"\bband ?saw\b"), _rx(r"\bband ?saw\b")),
    "router": (_rx(r"\b(?:trim )?router\b"), _rx(r"\brouter\b")),
    "drill": (_rx(r"\bdrill\b|\bpre-?drill|\bpilot holes?\b|\bcountersink"), _rx(r"\bdrill\b|\bdriver\b")),
    "impact driver": (_rx(r"\bimpact driver\b"), _rx(r"\bimpact driver\b")),
    "clamps": (_rx(r"(?<!vise )\bclamp(?:s|ed|ing)?\b(?! (?:the \w+ |it |them )?(?:upright |flat )?in (?:the|a) vise)"), _rx(r"\bclamps?\b")),
    "pocket-hole jig": (_rx(r"\bpocket[- ]hole"), _rx(r"\bpocket[- ]hole jig\b")),
    "random orbit sander": (_rx(r"\b(?:random[- ]orbit(?:al)?|orbital|palm|belt) sander\b"), _rx(r"\bsander\b")),
    "sandpaper": (_rx(r"\bsand(?:ing)? (?:to|with|through|down|smooth|all|every|the|each|edges)\b|\b\d{2,3}[- ]grit\b"), _rx(r"\bsand(?:paper|ing)\b|\bsander\b|\babrasive\b")),
    "stud finder": (_rx(r"\bstud finder\b|\blocate (?:the )?studs?\b|\bfind (?:the )?studs?\b"), _rx(r"\bstud finder\b")),
    "level": (_rx(r"\b(?:with|using|use|against) (?:a |the |your )?(?:torpedo |box |spirit |\d+ (?:in|ft) )?level\b|\b(?:torpedo|box|spirit|\d+ (?:in|ft)) level\b|\bcheck(?:ing)? (?:it |them )?(?:for |is )?(?:level|plumb)\b|\bset (?:it |them )?plumb\b|\b(?:is|are) plumb\b"), _rx(r"\blevel\b")),
    "framing square": (_rx(r"\b(?:framing|carpenter'?s|try|combination) square\b"), _rx(r"\b(?:framing|carpenter'?s|try|combination) square\b")),
    "speed square": (_rx(r"\bspeed square\b"), _rx(r"\bspeed square\b")),
    "hammer": (_rx(r"\bhammer\b"), _rx(r"\bhammer\b")),
    "mallet": (_rx(r"\bmallet\b"), _rx(r"\bmallet\b|\bmaul\b")),
    "chisel": (_rx(r"\bchisel\b"), _rx(r"\bchisel\b")),
    "utility knife": (_rx(r"\butility knife\b|\bbox cutter\b"), _rx(r"\butility knife\b|\bbox cutter\b")),
    "screwdriver": (_rx(r"\b(?:a|the|with a|phillips|flathead) screwdriver\b"), _rx(r"\bscrewdriver\b|\bdriver bits?\b")),
    "wrench": (_rx(r"\b(?:adjustable |socket |pipe |torque )?wrench\b|\bsocket set\b"), _rx(r"\bwrench\b|\bsocket\b")),
    "pliers": (_rx(r"\bpliers\b"), _rx(r"\bpliers\b")),
    "wire stripper": (_rx(r"\bwire strippers?\b|\bstrip (?:the |each )?(?:wire|insulation)"), _rx(r"\bwire strippers?\b")),
    "soldering iron": (_rx(r"\bsolder"), _rx(r"\bsoldering iron\b|\bsolder(?:ing)? station\b")),
    "multimeter": (_rx(r"\bmultimeter\b|\bvoltage tester\b"), _rx(r"\bmultimeter\b|\bvoltage tester\b")),
    "welder": (_rx(r"\bweld(?:s|ed|ing)?\b|\btack\b"), _rx(r"\bwelder\b")),
    "welding helmet": (_rx(r"\bweld(?:s|ed|ing)?\b"), _rx(r"\bwelding helmet\b|\bauto[- ]darkening\b")),
    "angle grinder": (_rx(r"\bangle grinder\b|\bgrind(?:s|ing)?\b|\bflap disc\b|\bcut-?off wheel\b"), _rx(r"\bgrinder\b")),
    "forge": (_rx(r"\b(?:the|a|your|gas|coal|propane) forge\b"), _rx(r"\bforge\b|\bfire ?bricks?\b")),
    "anvil": (_rx(r"\banvil\b"), _rx(r"\banvil\b")),
    "tongs": (_rx(r"\btongs\b"), _rx(r"\btongs\b")),
    "vise": (_rx(r"\bvise\b|\bvice\b"), _rx(r"\bvise\b|\bvice\b")),
    "file": (_rx(r"\b(?:a |the |mill |bastard |metal )file\b"), _rx(r"\bfiles?\b")),
    "staple gun": (_rx(r"\bstaple gun\b|\bstaple (?:the|it)\b"), _rx(r"\bstaple gun\b|\bstapler\b")),
    "caulk gun": (_rx(r"\bcaulk(?:ing)? gun\b"), _rx(r"\bcaulk(?:ing)? gun\b")),
    "tin snips": (_rx(r"\b(?:tin|aviation) snips\b"), _rx(r"\bsnips\b")),
    "bolt cutters": (_rx(r"\bbolt cutters?\b"), _rx(r"\bbolt cutters?\b")),
    "trowel": (_rx(r"\btrowel\b"), _rx(r"\btrowel\b")),
    "shovel": (_rx(r"\bshovel\b|\bspade\b"), _rx(r"\bshovel\b|\bspade\b")),
    "wheelbarrow": (_rx(r"\bwheelbarrow\b"), _rx(r"\bwheelbarrow\b")),
    "tamper": (_rx(r"\btamp(?:er|ed|ing)?\b"), _rx(r"\btamp(?:er)?\b")),
    "mixing paddle": (_rx(r"\bmixing paddle\b|\bpaddle mixer\b"), _rx(r"\bpaddle\b|\bmixer\b")),
    "heat gun": (_rx(r"\bheat gun\b"), _rx(r"\bheat gun\b")),
    "edge banding iron": (_rx(r"\bedge ?banding\b"), _rx(r"\bedge ?banding\b")),
    "stitching awl": (_rx(r"\b(?:stitching )?awl\b"), _rx(r"\bawl\b")),
    "stitching chisel": (_rx(r"\bpricking iron\b|\bstitching (?:chisel|iron)\b"), _rx(r"\bpricking iron\b|\bstitching (?:chisel|iron)\b")),
    "sewing needles": (_rx(r"\bneedles?\b|\bsaddle stitch"), _rx(r"\bneedles?\b")),
    "sewing machine": (_rx(r"\bsewing machine\b"), _rx(r"\bsewing machine\b")),
    "rivet setter": (_rx(r"\brivet"), _rx(r"\brivet")),
    "edge beveler": (_rx(r"\bedge beveler\b"), _rx(r"\bedge beveler\b")),
}


def _load_apply_kits():
    spec = importlib.util.spec_from_file_location("apply_kits", ROOT / "scripts" / "apply-kits.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _at_base(base: str, path: Path) -> dict | None:
    rel = path.relative_to(ROOT).as_posix()
    shown = subprocess.run(["git", "-C", str(ROOT), "show", f"{base}:{rel}"], capture_output=True, text=True)
    return json.loads(shown.stdout) if shown.returncode == 0 else None


def check(path: Path, registry: dict, replaces: dict, base: str) -> list[str]:
    project = json.loads(path.read_text(encoding="utf-8"))
    kit_items = [item for kit in project.get("kits", []) for item in registry[kit]["items"]]
    names = [line["name"] for line in project["materials"]] + [item["name"] for item in kit_items]
    issues = []

    for number, step in enumerate(project["steps"], start=1):
        for tool, (used, provides) in TOOLS.items():
            if used.search(step) and not any(provides.search(name) for name in names):
                issues.append(f"step {number} uses: {tool} (not on the list or in its kits)")

    before = _at_base(base, path)
    if before is not None:
        now = {line["id"] for line in project["materials"]}
        for line in before["materials"]:
            if line["id"] not in now:
                issues.append(f"line id {line['id']} ({line['name']}) was removed; keep ids, old cart links use them")

    patterns = {item["id"]: replaces[item["id"]] for item in kit_items}
    for line in project["materials"]:
        for item_id, pattern in patterns.items():
            if pattern.search(line["name"]):
                issues.append(f"own line {line['id']} ({line['name']}) duplicates kit item {item_id}")
    return issues


def main(argv: list[str]) -> int:
    base = "HEAD"
    if "--base" in argv:
        at = argv.index("--base")
        base = argv[at + 1]
        argv = argv[:at] + argv[at + 2:]
    stems = set(argv)
    paths = [p for p in sorted(FIXTURES.glob("*.json")) if not stems or p.stem in stems]
    if stems - {p.stem for p in paths}:
        sys.exit(f"no fixture named {sorted(stems - {p.stem for p in paths})}")

    registry = json.loads((CONTRACT / "kits.json").read_text(encoding="utf-8"))
    replaces = _load_apply_kits().REPLACES
    failed = 0
    for path in paths:
        issues = check(path, registry, replaces, base)
        if issues:
            failed += 1
            print(f"{path.stem}:")
            for issue in issues:
                print(f"  - {issue}")

    queries = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "sync-queries.py"), "--check"])
    print(f"\n{failed} of {len(paths)} project(s) with issues")
    return 1 if failed or queries.returncode else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
