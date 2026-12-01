// Pure math and row-shaping for the materials grid (components/materials-grid.tsx), kept free of
// AG Grid so it is unit-testable. All money is integer cents (lib/money.ts); an owned line costs 0.
import { toCents } from "./money";

export type Category = "tool" | "material";

// A grid group: the shared kit (contract/kits.json, pre-ticked as owned) or a line category.
export type Group = "kit" | Category;

export type LineInput = {
  id: string;
  category: Category;
  qty: number;
  price: string; // contract money string, e.g. "3.28"
  owned: boolean;
};

// Every group's label; key order is display order (the kit first, then tools, then materials).
export const GROUP_LABEL = { kit: "Your kit", tool: "Tools", material: "Materials" } as const satisfies Record<Group, string>;
export const GROUP_ORDER = Object.keys(GROUP_LABEL) as readonly Group[];

// Kit lines sit in the kit group whatever their category; every other line in its category's group.
export const groupOf = (line: { kit?: string | null; category: Category }): Group => (line.kit ? "kit" : line.category);

type GroupedLine = LineInput & { group?: Group };

export function lineCents(line: Pick<LineInput, "qty" | "price" | "owned">): number {
  return line.owned ? 0 : line.qty * toCents(line.price);
}

export function totalCents(lines: readonly LineInput[]): number {
  return lines.reduce((sum, line) => sum + lineCents(line), 0);
}

export function subtotalsByGroup(lines: readonly GroupedLine[]): Record<Group, number> {
  const out: Record<Group, number> = { kit: 0, tool: 0, material: 0 };
  for (const line of lines) if (line.group) out[line.group] += lineCents(line);
  return out;
}

// Synthetic rows the grid renders next to real lines. `cents` is precomputed for them.
export type SummaryRow = {
  id: string;
  kind: "header" | "subtotal" | "total";
  group?: Group;
  name: string;
  cents: number;
};

export const headerRow = (group: Group, count: number): SummaryRow => ({
  id: `header:${group}`,
  kind: "header",
  group,
  name: `${GROUP_LABEL[group]} (${count})`,
  cents: 0,
});

export const subtotalRow = (group: Group, cents: number): SummaryRow => ({
  id: `subtotal:${group}`,
  kind: "subtotal",
  group,
  name: `${GROUP_LABEL[group]} subtotal`,
  cents,
});

export const totalRow = (cents: number): SummaryRow => ({ id: "total", kind: "total", name: "Total", cents });

// Header and subtotal rows for every non-empty group. The grid sorts these along with the lines,
// then reorders them with arrangeGroups.
export function groupSummaryRows(lines: readonly GroupedLine[]): SummaryRow[] {
  const subtotals = subtotalsByGroup(lines);
  return GROUP_ORDER.flatMap((group) => {
    const count = lines.filter((l) => l.group === group).length;
    return count === 0 ? [] : [headerRow(group, count), subtotalRow(group, subtotals[group])];
  });
}

// Community fallback for row grouping. Given nodes in the order the grid sorted them, return
// the groups in GROUP_ORDER; each group is: header, its lines in the sorted order, subtotal.
// Pass `groupOf` to read a node's group and `kindOf` to tell lines from summary rows.
export function arrangeGroups<T>(
  nodes: readonly T[],
  groupOf: (node: T) => Group | undefined,
  kindOf: (node: T) => "line" | "header" | "subtotal",
): T[] {
  const out: T[] = [];
  for (const group of GROUP_ORDER) {
    const inGroup = nodes.filter((n) => groupOf(n) === group);
    const header = inGroup.find((n) => kindOf(n) === "header");
    const subtotal = inGroup.find((n) => kindOf(n) === "subtotal");
    if (header) out.push(header);
    out.push(...inGroup.filter((n) => kindOf(n) === "line"));
    if (subtotal) out.push(subtotal);
  }
  return out;
}

// Enterprise path: the grid's row-group keys are Group values, sorted in GROUP_ORDER; an unknown
// key sorts last so a new group never hides the known ones.
export function compareGroupKeys(a: string | null | undefined, b: string | null | undefined): number {
  const rank = (k: string | null | undefined) => {
    const i = GROUP_ORDER.indexOf(k as Group);
    return i === -1 ? GROUP_ORDER.length : i;
  };
  return rank(a) - rank(b);
}

// Display label for a group key ("tool" -> "Tools"); an unknown key is shown as-is.
export function groupLabel(key: string | null | undefined): string {
  return key != null && key in GROUP_LABEL ? GROUP_LABEL[key as Group] : (key ?? "");
}
