"""Shared tool kits (contract/kits.json) as the API's users see them: extra lines, owned by default."""

import json
from decimal import Decimal
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.store import FixtureStore

CONTRACT = Path(__file__).resolve().parents[2] / "contract"
CHAIR = json.loads((CONTRACT / "fixtures" / "chair.json").read_text())


def _item(item_id: str, price: str) -> dict:
    return {
        "id": item_id,
        "name": f"{item_id} name",
        "qty": 2,
        "unit": "each",
        "category": "tool",
        "channel3ProductId": None,
        "price": price,
        "currency": "USD",
        "retailer": "The Home Depot",
        "productUrl": f"https://www.homedepot.com/s/{item_id}",
        "imageUrl": None,
        "alternatives": [],
    }


KITS = {
    "basics": {"title": "Basics", "items": [_item("tape", "9.97"), _item("glasses", "4.98")]},
    "safety": {"title": "Safety", "items": [_item("glasses", "4.98"), _item("earmuffs", "19.97")]},
}


def _write(tmp_path: Path, kits: list[str]) -> tuple[Path, Path]:
    fixtures = tmp_path / "fixtures"
    fixtures.mkdir()
    (fixtures / "chair.json").write_text(json.dumps({**CHAIR, "kits": kits}))
    kits_file = tmp_path / "kits.json"
    kits_file.write_text(json.dumps(KITS))
    return fixtures, kits_file


@pytest.fixture
def kit_client(tmp_path: Path) -> TestClient:
    fixtures, kits_file = _write(tmp_path, ["basics", "safety"])
    return TestClient(create_app(fixtures=fixtures, kits=kits_file))


def _kit_lines(project: dict) -> list[dict]:
    return [m for m in project["materials"] if m.get("kit") is not None]


def test_project_gets_one_owned_line_per_kit_item(kit_client: TestClient) -> None:
    project = kit_client.get(f"/projects/{CHAIR['slug']}").json()
    own_ids = [m["id"] for m in CHAIR["materials"]]
    assert [m["id"] for m in project["materials"]][: len(own_ids)] == own_ids
    kit_lines = _kit_lines(project)
    # glasses is in both kits and is listed once, under the first kit that has it.
    assert [(m["id"], m["kit"]) for m in kit_lines] == [
        ("kit-tape", "basics"),
        ("kit-glasses", "basics"),
        ("kit-earmuffs", "safety"),
    ]
    assert all(m["ownedDefault"] is True for m in kit_lines)
    assert kit_lines[2]["price"] == "19.97" and kit_lines[2]["qty"] == 2
    assert all(m["kit"] is None for m in project["materials"][: len(own_ids)])


def test_gallery_counts_only_the_projects_own_lines(kit_client: TestClient) -> None:
    summary = next(p for p in kit_client.get("/projects").json() if p["id"] == CHAIR["id"])
    assert summary["lineCount"] == len(CHAIR["materials"])
    own_total = sum(Decimal(m["price"]) * m["qty"] for m in CHAIR["materials"])
    assert summary["estimatedTotal"] == str(own_total)


def test_unticked_kit_line_is_bought_and_ticked_one_is_not(kit_client: TestClient) -> None:
    bought = kit_client.post("/agent/build-cart", json={"projectId": CHAIR["id"], "owned": []}).json()
    tape = next(line for line in bought["lines"] if line["lineId"] == "kit-tape")
    assert tape["lineTotal"] == "19.94"

    owned = kit_client.post("/agent/build-cart", json={"projectId": CHAIR["id"], "owned": ["kit-tape"]}).json()
    assert "kit-tape" not in {line["lineId"] for line in owned["lines"]}
    assert owned["skippedLineIds"] == ["kit-tape"]
    assert Decimal(bought["subtotal"]) - Decimal(owned["subtotal"]) == Decimal("19.94")


def test_unknown_kit_id_fails_store_load(tmp_path: Path) -> None:
    fixtures, kits_file = _write(tmp_path, ["basics", "no-such-kit"])
    with pytest.raises(ValueError, match="no-such-kit"):
        FixtureStore.from_dir(fixtures, kits_file)

