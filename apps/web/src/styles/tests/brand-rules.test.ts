import { readFileSync, readdirSync, statSync } from "node:fs";
import { join, resolve } from "node:path";
import { describe, expect, it } from "vitest";

const src = resolve(__dirname, "../..");

function sourceFiles(dir: string): string[] {
  return readdirSync(dir).flatMap((name) => {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) return name === "tests" ? [] : sourceFiles(path);
    return path.endsWith(".tsx") || path.endsWith(".ts") ? [path] : [];
  });
}

const literal = /"[^"\n]*"|'[^'\n]*'|`[^`]*`/g;
const onAccent = /(^|[\s:"'`])bg-accent\b/;
// `text-primary` or `border-primary[/nn]`, but not `text-primary-foreground`.
const primaryInk = /(^|[\s"'`])(text|border)-primary(?=[\s/"'`]|$)/;

describe("brand rules in class strings", () => {
  it("never puts primary (Deep Copper / Verdigris) text or borders on the accent (Sand) surface", () => {
    const offenders = sourceFiles(src).flatMap((file) =>
      (readFileSync(file, "utf8").match(literal) ?? [])
        .filter((s) => onAccent.test(s) && primaryInk.test(s))
        .map((s) => `${file.slice(src.length + 1)}: ${s.slice(0, 120)}`),
    );
    expect(offenders).toEqual([]);
  });

  it("keeps the global card shadow at zero specificity so shadow and ring utilities win", () => {
    const css = readFileSync(resolve(src, "styles/globals.css"), "utf8");
    expect(css).toContain(":where(.border.bg-surface)");
    expect(css).not.toMatch(/^\s*\.border\.bg-surface\s*\{/m);
  });
});
