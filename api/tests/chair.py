"""The chair fixture as the UI first shows it: the lines ticked "Already own it" by default.

The drill is the chair's own owned-default line; the rest are its kits' lines (shop-basics,
power-tool-safety, finishing in contract/kits.json), all owned by default, in kit order.
"""

CHAIR_ID = "proj-chair"
CHAIR_OWNED_DEFAULT = [
    "chair-drill",
    "kit-tape-measure",
    "kit-carpenter-pencils",
    "kit-speed-square",
    "kit-safety-glasses",
    "kit-hearing-protection",
    "kit-dust-masks",
    "kit-sandpaper-assortment",
    "kit-paint-brush",
    "kit-lint-free-rags",
]
