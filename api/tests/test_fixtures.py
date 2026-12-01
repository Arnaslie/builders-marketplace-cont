"""Flagship fixtures (#17): complete, valid, and fully covered by Channel3 search phrases."""

import json
from pathlib import Path

import pytest

from app.models import Project
from app.prices import PriceCache

CONTRACT = Path(__file__).resolve().parents[2] / "contract"
FIXTURES = sorted((CONTRACT / "fixtures").glob("*.json"))
PRICES = CONTRACT / "prices.json"


def _load(path: Path) -> Project:
    return Project.model_validate(json.loads(path.read_text()))


# Fewer than 10 of their own lines. The outline-only projects in
# docs/reviews/steps-vs-tools-audit.md; strict, so a rewritten project must leave this list.
THIN = {
    "cedar-gate", "cedar-planter-boxes", "chair", "closet-wardrobe-rack", "corner-workbench",
    "dog-food-stand", "floating-shelves", "floating-wall-shelf", "garden-storage-bench",
    "kids-chalk-table", "magnetic-spice-rack", "parallettes-pair", "pegboard-tool-rack",
    "potting-bench", "shoe-shelf", "tomato-cages",
}


def _flagship_params() -> list:
    thin = pytest.mark.xfail(strict=True, reason="fewer than 10 own lines; see steps-vs-tools audit")
    return [pytest.param(p, id=p.stem, marks=thin if p.stem in THIN else ()) for p in FIXTURES]


@pytest.mark.parametrize("path", _flagship_params())
def test_flagship_is_complete(path: Path) -> None:
    project = _load(path)
    assert "STUB" not in project.summary
    assert len(project.steps) >= 5
    assert len(project.materials) >= 10
    assert {m.category for m in project.materials} == {"material", "tool"}
    assert len({m.id for m in project.materials}) == len(project.materials)


def test_every_line_has_a_channel3_query() -> None:
    queries = json.loads((CONTRACT / "channel3-queries.json").read_text())
    queries.pop("_about")
    line_ids = {m.id for path in FIXTURES for m in _load(path).materials}
    assert set(queries) == line_ids
    assert all(q.strip() for q in queries.values())


@pytest.mark.skipif(not PRICES.exists(), reason="contract/prices.json not generated yet")
def test_committed_price_cache_matches_fixtures() -> None:
    """prices.json parses, every key is a real project/line, and prices are in the project currency."""
    cache = PriceCache.load(PRICES)
    projects = {p.id: p for p in map(_load, FIXTURES)}
    for table in (cache.projects, cache.misses):
        for project_id, lines in table.items():
            assert project_id in projects, f"unknown project {project_id} in prices.json"
            stale = set(lines) - {m.id for m in projects[project_id].materials}
            assert not stale, f"prices.json has lines no fixture has: {sorted(stale)}; re-run the price cache"
    for project_id, lines in cache.projects.items():
        assert {e.currency for e in lines.values()} <= {projects[project_id].currency}
