import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";

const css = readFileSync(resolve(__dirname, "../tokens.css"), "utf8");

/** Returns the `--color-*` values of the first block that starts with `selector`. */
function block(selector: string): Record<string, string> {
  const start = css.indexOf(selector);
  if (start < 0) throw new Error(`missing ${selector}`);
  const open = css.indexOf("{", start);
  const close = css.indexOf("}", open);
  const out: Record<string, string> = {};
  for (const m of css.slice(open + 1, close).matchAll(/(--color-[a-z-]+):\s*([\d ]+);/g)) out[m[1]] = m[2].trim();
  return out;
}

const light = block(":root {");
const dark = block('[data-theme="dark"] {');
const media = block(':root:not([data-theme="light"]) {');

const original = [
  "primary", "primary-dark", "on-primary", "text", "background", "surface", "accent", "on-accent",
  "muted", "border", "warning", "error", "success", "info", "sidebar", "on-sidebar",
].map((n) => `--color-${n}`);

function lum(rgb: string): number {
  const [r, g, b] = rgb.split(" ").map((v) => {
    const c = Number(v) / 255;
    return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}
function contrast(a: string, b: string): number {
  const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p);
  return (x + 0.05) / (y + 0.05);
}

describe("Tabayyun tokens", () => {
  it("light theme uses the brand palette", () => {
    expect(light["--color-background"]).toBe("246 241 232");
    expect(light["--color-primary"]).toBe("154 84 40");
    expect(light["--color-text"]).toBe("23 25 28");
    expect(light["--color-surface"]).toBe("255 255 255");
    expect(light["--color-accent"]).toBe("233 220 198");
    expect(light["--color-sidebar"]).toBe("23 25 28");
    expect(light["--color-copper"]).toBe("192 115 63");
    expect(light["--color-verdigris"]).toBe("60 198 176");
  });

  it("dark theme keeps Verdigris on Ink", () => {
    expect(dark["--color-primary"]).toBe("60 198 176");
    expect(dark["--color-background"]).toBe("23 25 28");
    expect(dark["--color-surface"]).toBe("23 25 28");
    expect(dark["--color-sidebar"]).toBe("23 25 28");
    expect(dark["--color-primary-dark"]).toBe("246 241 232");
  });

  it("both dark blocks are identical", () => {
    expect(media).toEqual(dark);
  });

  it("no original token name is removed", () => {
    for (const set of [light, dark, media]) for (const name of original) expect(set).toHaveProperty(name);
  });

  const pairs: [string, string][] = [
    ["text", "background"], ["text", "surface"], ["muted", "background"], ["muted", "surface"],
    ["on-primary", "primary"], ["primary", "surface"], ["primary", "background"], ["on-sidebar", "sidebar"],
    ["error", "surface"], ["warning", "surface"], ["success", "surface"], ["info", "surface"],
    ["on-accent", "accent"],
  ];
  for (const [theme, set] of [["light", light], ["dark", dark]] as const) {
    for (const [fg, bg] of pairs) {
      it(`${theme}: ${fg} on ${bg} reaches AA`, () => {
        expect(contrast(set[`--color-${fg}`], set[`--color-${bg}`])).toBeGreaterThanOrEqual(4.5);
      });
    }
  }
});
