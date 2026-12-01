# Rewriting project instructions

The standard every project in `contract/fixtures/` is rewritten to. The findings per project are
in [the steps-vs-tools audit](reviews/steps-vs-tools-audit.md).

## The reader

Someone who has used a drill and a circular saw but has never built this project. They have the
page open, the tool list beside them, and nothing else. A step works if they can do it without a
video and without guessing a number.

## A step

- **One operation, in order.** Cut, then drill, then assemble. A step may do two small things that
  share a setup ("mark and drill the four holes"), never two setups.
- **Every number the builder needs.** Lengths, widths, depths, angles, spacing, screw sizes,
  hole sizes, cure and dry times. If a part's size depends on another part, say the result ("the
  front strip is 2 3/4 in wide, the height of the box"). Inches with fractions, like the fixtures
  already use (`3 1/2 in`).
- **Name the tool when the tool matters.** "Rip with the circular saw against a clamped straight
  edge", not "rip the strip". A tool named in a step must be on the project's list or in one of its
  kits; `scripts/check-rewrite.py` fails the project otherwise.
- **Safe as written.** No freehand rips of narrow stock, no cuts that need a hand near the blade,
  push sticks or a clamped guide where a pro would use one, hot-work and dust warnings where they
  apply. Joints that carry load get screws or a real joint, not glue alone.
- **A check at the end of the step when it can go wrong.** "Measure both diagonals; they should
  match within 1/16 in."
- **One to three sentences.** The fixtures are plain strings rendered as a numbered list. No
  markdown, no line breaks.

Aim for 6 to 12 steps. More short steps beat fewer long ones.

## The list

- **Add every tool and material the steps use** that is not already a line or in the project's
  kits. Name it the way a shopper would search for it, with a realistic price, a retailer, and a
  retailer search URL in the same form as the existing lines (`https://www.homedepot.com/s/...`,
  `https://www.amazon.com/s?k=...`). `channel3ProductId` and `imageUrl` stay `null`,
  `alternatives` stays `[]`, `ownedDefault` is `false` unless it is a tool almost everyone owns.
- **Stock must cover the cut list.** Add up the parts and make sure the boards or sheets listed are
  enough, with some waste.
- **Never rename or remove an existing line id.** Old cart links carry them. Change a line's
  name, qty or price if it is wrong; add new lines with new ids of the form `<slug>-<thing>`.
- **Don't add everyday tools the kits already give** (tape measure, pencils, speed square, safety
  glasses, hearing protection, dust masks, sandpaper assortment, paint brush, rags, stud finder,
  level, drill bit set, fire extinguisher, face shield, soapstone, wire brush). If a project needs
  a kit it doesn't have, say so in your report instead of adding the items as lines.

## Also update

- `estimatedHours` and `difficulty` if the honest numbers changed.
- `summary` only if it promises something the steps no longer do.

## Before you hand it back

```
python3 -I scripts/sync-queries.py
python3 -I scripts/check-rewrite.py <slug> ...
cd api && .venv/bin/python -m pytest -q tests/test_fixtures.py tests/test_catalog.py
```

A project that now has 10 or more of its own lines comes off the `THIN` list in
`api/tests/test_fixtures.py`; its test reports an unexpected pass until it does.
