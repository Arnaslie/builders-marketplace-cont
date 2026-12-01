import { describe, expect, it } from "vitest";
import {
  arrangeGroups,
  compareGroupKeys,
  groupLabel,
  groupOf,
  groupSummaryRows,
  lineCents,
  subtotalsByGroup,
  totalCents,
  type Group,
  type LineInput,
} from "./grid-totals";

const line = (id: string, category: LineInput["category"], qty: number, price: string, owned = false) => ({
  id,
  category,
  group: category as Group,
  qty,
  price,
  owned,
});

const lines = [
  line("saw", "tool", 1, "24.99"),
  line("clamp", "tool", 2, "9.50"),
  line("wood", "material", 3, "3.28"),
  line("screws", "material", 1, "0.10"),
];

describe("line, subtotal and total math (integer cents)", () => {
  it("multiplies qty by unit price in cents", () => {
    expect(lineCents(lines[1])).toBe(1900);
    expect(lineCents(lines[3])).toBe(10);
  });

  it("sums without float drift (0.10 + 0.20 style cases)", () => {
    const drift = [line("a", "material", 3, "0.10"), line("b", "material", 1, "0.20")];
    expect(totalCents(drift)).toBe(50);
  });

  it("subtotals per group add up to the total", () => {
    const sub = subtotalsByGroup(lines);
    expect(sub).toEqual({ kit: 0, tool: 4399, material: 994 });
    expect(sub.tool + sub.material).toBe(totalCents(lines));
    expect(totalCents(lines)).toBe(5393);
  });

  it("an owned toggle zeroes the line out of total and subtotal", () => {
    const toggled = lines.map((l) => (l.id === "saw" ? { ...l, owned: true } : l));
    expect(lineCents(toggled[0])).toBe(0);
    expect(subtotalsByGroup(toggled).tool).toBe(1900);
    expect(totalCents(toggled)).toBe(5393 - 2499);
  });

  it("a qty edit changes total and only its own subtotal", () => {
    const edited = lines.map((l) => (l.id === "wood" ? { ...l, qty: 5 } : l));
    expect(subtotalsByGroup(edited)).toEqual({ kit: 0, tool: 4399, material: 1650 });
    expect(totalCents(edited)).toBe(6049);
  });

  it("everything owned totals zero; no lines totals zero", () => {
    expect(totalCents(lines.map((l) => ({ ...l, owned: true })))).toBe(0);
    expect(totalCents([])).toBe(0);
  });
});

describe("group rows", () => {
  it("emits header + subtotal for each non-empty group, tools first", () => {
    const rows = groupSummaryRows(lines);
    expect(rows.map((r) => r.id)).toEqual(["header:tool", "subtotal:tool", "header:material", "subtotal:material"]);
    expect(rows[0].name).toBe("Tools (2)");
    expect(rows[1].cents).toBe(4399);
    expect(rows[3].cents).toBe(994);
  });

  it("puts kit lines in their own 'Your kit' group, first, whatever their category", () => {
    const kitLines = [
      { ...line("kit-tape-measure", "tool", 1, "9.97", true), group: groupOf({ kit: "shop-basics", category: "tool" }) },
      { ...line("kit-dust-masks", "material", 1, "14.97", true), group: groupOf({ kit: "power-tool-safety", category: "material" }) },
    ];
    const all = [...lines, ...kitLines];
    const rows = groupSummaryRows(all);
    expect(rows.map((r) => r.id)).toEqual([
      "header:kit",
      "subtotal:kit",
      "header:tool",
      "subtotal:tool",
      "header:material",
      "subtotal:material",
    ]);
    expect(rows[0].name).toBe("Your kit (2)");
    expect(rows[1].cents).toBe(0); // pre-ticked as owned
    expect(rows[3].cents).toBe(4399); // the kit's tool is not counted under Tools

    type N = { id: string; group?: Group; kind: "line" | "header" | "subtotal" };
    const nodes: N[] = [
      ...all.map((l): N => ({ id: l.id, group: l.group, kind: "line" })),
      ...rows.map((r): N => ({ id: r.id, group: r.group, kind: r.kind as "header" | "subtotal" })),
    ];
    const ids = arrangeGroups(nodes, (n) => n.group, (n) => n.kind).map((n) => n.id);
    expect(ids.slice(0, 4)).toEqual(["header:kit", "kit-tape-measure", "kit-dust-masks", "subtotal:kit"]);
    expect(new Set(ids).size).toBe(ids.length); // summary row ids never collide with line ids
  });

  it("groupOf keeps an own line in its category's group", () => {
    expect(groupOf({ kit: null, category: "tool" })).toBe("tool");
    expect(groupOf({ category: "material" })).toBe("material");
  });

  it("omits a group with no lines", () => {
    const rows = groupSummaryRows(lines.filter((l) => l.category === "material"));
    expect(rows.map((r) => r.id)).toEqual(["header:material", "subtotal:material"]);
  });

  it("arrangeGroups puts tools then materials, header first, subtotal last, keeping sorted order inside", () => {
    type N = { id: string; group?: "tool" | "material"; kind: "line" | "header" | "subtotal" };
    // As the grid might hand them over after sorting by name descending: groups interleaved.
    const sorted: N[] = [
      { id: "wood", group: "material", kind: "line" },
      { id: "subtotal:tool", group: "tool", kind: "subtotal" },
      { id: "saw", group: "tool", kind: "line" },
      { id: "header:material", group: "material", kind: "header" },
      { id: "clamp", group: "tool", kind: "line" },
      { id: "screws", group: "material", kind: "line" },
      { id: "header:tool", group: "tool", kind: "header" },
      { id: "subtotal:material", group: "material", kind: "subtotal" },
    ];
    const out = arrangeGroups(sorted, (n) => n.group, (n) => n.kind).map((n) => n.id);
    expect(out).toEqual([
      "header:tool",
      "saw",
      "clamp",
      "subtotal:tool",
      "header:material",
      "wood",
      "screws",
      "subtotal:material",
    ]);
  });
});

describe("compareGroupKeys (Enterprise group order)", () => {
  it("puts the kit first, then tools, then materials", () => {
    expect(["material", "tool", "kit"].sort(compareGroupKeys)).toEqual(["kit", "tool", "material"]);
  });

  it("puts an unknown or missing key last", () => {
    expect(["other", "material", null, "tool"].sort(compareGroupKeys)).toEqual(["tool", "material", "other", null]);
  });
});

describe("groupLabel", () => {
  it("labels the known groups and passes others through", () => {
    expect(groupLabel("kit")).toBe("Your kit");
    expect(groupLabel("tool")).toBe("Tools");
    expect(groupLabel("material")).toBe("Materials");
    expect(groupLabel("other")).toBe("other");
    expect(groupLabel(null)).toBe("");
  });
});
