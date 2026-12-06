// WBS 5.3.3 · final check of the Arabic pass (5.3.1): Arabic and English messages have the same keys,
// no empty text, and the same {placeholders}, so no page shows a raw key or a broken sentence.
import { describe, expect, it } from "vitest";

import ar from "../messages/ar.json";
import en from "../messages/en.json";

type Tree = { [key: string]: string | Tree };

function flatten(tree: Tree, prefix = ""): Record<string, string> {
  const out: Record<string, string> = {};
  for (const [k, v] of Object.entries(tree)) {
    const key = prefix ? `${prefix}.${k}` : k;
    if (typeof v === "string") out[key] = v;
    else Object.assign(out, flatten(v, key));
  }
  return out;
}

const placeholders = (text: string) => [...text.matchAll(/\{(\w+)/g)].map((m) => m[1]).sort();

const AR = flatten(ar as Tree);
const EN = flatten(en as Tree);

describe("messages: Arabic and English match", () => {
  it("have exactly the same keys", () => {
    expect(Object.keys(AR).sort()).toEqual(Object.keys(EN).sort());
  });

  it("have no empty text", () => {
    expect(Object.entries(AR).filter(([, v]) => !v.trim())).toEqual([]);
    expect(Object.entries(EN).filter(([, v]) => !v.trim())).toEqual([]);
  });

  it("use the same placeholders in both languages", () => {
    const differ = Object.keys(EN).filter((k) => placeholders(EN[k] ?? "").join() !== placeholders(AR[k] ?? "").join());
    expect(differ).toEqual([]);
  });

  it("the Arabic text is Arabic", () => {
    const latinOnly = Object.entries(AR).filter(([, v]) => /[A-Za-z]/.test(v) && !/[؀-ۿ]/.test(v));
    expect(latinOnly.map(([k]) => k)).toEqual([]);
  });
});
