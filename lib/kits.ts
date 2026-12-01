// Web mirror of api/app/kits.py expand_kits, for the offline fixture loader (lib/api/client.ts).
// Each item of a project's kits becomes one owned-by-default line, id "kit-<item id>"; an item in
// two of the project's kits is added once. Ids, order and ownedDefault match the API.
import type { MaterialLine, Project } from "./api/client";

export type KitItem = Omit<MaterialLine, "ownedDefault" | "kit">;
export type Kit = { title: string; items: KitItem[] };
export type KitRegistry = Readonly<Record<string, Kit>>;

// The project's own lines, without the shared kit lines (api/app/kits.py own_lines).
export const ownLines = (project: Pick<Project, "materials">): MaterialLine[] => project.materials.filter((line) => !line.kit);

export function expandKits(project: Project, kits: KitRegistry): Project {
  const added = new Map<string, MaterialLine>();
  for (const kitId of project.kits) {
    const kit = kits[kitId];
    if (!kit) throw new Error(`project ${project.id} uses unknown kit ${kitId}`);
    for (const item of kit.items) {
      const id = `kit-${item.id}`;
      if (!added.has(id)) added.set(id, { ...item, id, kit: kitId, ownedDefault: true });
    }
  }
  return { ...project, materials: [...project.materials, ...added.values()] };
}
