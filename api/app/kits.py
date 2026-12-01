"""Shared tool kits (contract/kits.json): everyday tools many projects need, defined once.

A project lists the kits it uses in ``Project.kits``; at load time the store appends one
MaterialLine per kit item, ticked as already owned, so the cart and checkout see one flat list.
"""

from pathlib import Path

from pydantic import TypeAdapter

from .models import Kit, MaterialLine, Project

# api/app/kits.py -> parents[2] is the repo root.
DEFAULT_KITS_FILE = Path(__file__).resolve().parents[2] / "contract" / "kits.json"

_registry = TypeAdapter(dict[str, Kit])


def load_kits(path: Path) -> dict[str, Kit]:
    return _registry.validate_json(path.read_bytes())


def kit_line_id(item_id: str) -> str:
    return f"kit-{item_id}"


def expand_kits(project: Project, kits: dict[str, Kit]) -> Project:
    """The project with one owned-by-default line per item of its kits; an item in two kits is added once."""
    added: dict[str, MaterialLine] = {}
    for kit_id in project.kits:
        for item in kits[kit_id].items:
            line_id = kit_line_id(item.id)
            if line_id not in added:
                added[line_id] = MaterialLine.model_validate(
                    {**item.model_dump(by_alias=False), "id": line_id, "kit": kit_id, "owned_default": True}
                )
    return project.model_copy(update={"materials": [*project.materials, *added.values()]})


def own_lines(project: Project) -> list[MaterialLine]:
    """The project's own lines, without the shared kit lines."""
    return [line for line in project.materials if line.kit is None]
