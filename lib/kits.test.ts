import { afterEach, describe, expect, it, vi } from "vitest";
import { readdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import type { MaterialLine, Project } from "./api/client";
import { expandKits, type KitItem, type KitRegistry } from "./kits";
import { toCents } from "./money";

const contract = join(dirname(fileURLToPath(import.meta.url)), "..", "contract");
const readJson = (path: string) => JSON.parse(readFileSync(join(contract, path), "utf8"));

const item = (id: string, price: string): KitItem => ({
  id,
  name: id,
  qty: 1,
  unit: "each",
  category: "tool",
  channel3ProductId: null,
  price,
  currency: "USD",
  retailer: "The Home Depot",
  productUrl: `https://www.homedepot.com/s/${id}`,
  imageUrl: null,
  alternatives: [],
});

const kits: KitRegistry = {
  basics: { title: "Basics", items: [item("tape", "9.97"), item("glasses", "4.98")] },
  safety: { title: "Safety", items: [item("glasses", "4.98"), item("earmuffs", "19.97")] },
};

const ownLine = { ...item("saw", "99.00"), ownedDefault: false } as MaterialLine;
const project = { id: "p", kits: ["basics", "safety"], materials: [ownLine] } as unknown as Project;

describe("expandKits (mirror of api/app/kits.py)", () => {
  it("appends one owned line per kit item after the project's own lines; a shared item once", () => {
    const out = expandKits(project, kits);
    expect(out.materials.map((m) => [m.id, m.kit ?? null, m.ownedDefault])).toEqual([
      ["saw", null, false],
      ["kit-tape", "basics", true],
      ["kit-glasses", "basics", true],
      ["kit-earmuffs", "safety", true],
    ]);
  });

  it("throws on an unknown kit id", () => {
    expect(() => expandKits({ ...project, kits: ["nope"] }, kits)).toThrow(/nope/);
  });
});

describe("offline fixture loader", () => {
  afterEach(() => vi.unstubAllEnvs());

  async function offlineClient() {
    vi.resetModules();
    vi.stubEnv("NEXT_PUBLIC_API_URL", "");
    return import("./api/client");
  }

  it("serves every fixture with its kits expanded and a gallery total of its own lines only", async () => {
    const { getProject, listProjects } = await offlineClient();
    const registry = readJson("kits.json") as KitRegistry;
    const fixtures = readdirSync(join(contract, "fixtures")).map((f) => readJson(`fixtures/${f}`) as Project);
    const summaries = new Map((await listProjects()).map((s) => [s.slug, s]));
    expect(summaries.size).toBe(fixtures.length);
    for (const fixture of fixtures) {
      const served = await getProject(fixture.slug);
      const kitIds = [...new Set((fixture.kits ?? []).flatMap((k) => registry[k].items.map((i) => `kit-${i.id}`)))];
      expect(served!.materials.map((m) => m.id)).toEqual([...fixture.materials.map((m) => m.id), ...kitIds]);
      expect(served!.materials.slice(fixture.materials.length).every((m) => m.ownedDefault && m.kit)).toBe(true);

      const summary = summaries.get(fixture.slug)!;
      expect(summary.lineCount).toBe(fixture.materials.length);
      expect(toCents(summary.estimatedTotal)).toBe(fixture.materials.reduce((sum, m) => sum + m.qty * toCents(m.price), 0));
    }
  });
});
