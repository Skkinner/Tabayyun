import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import ar from "@/messages/platform/ar.json";
import en from "@/messages/platform/en.json";

const src = resolve(__dirname, "../..");
const files = [
  "messages/platform/en.json",
  "messages/platform/ar.json",
  ...["data-intelligence", "discovery", "watch-me-work", "platform"].flatMap((m) => [
    `features/${m}/messages/en.json`,
    `features/${m}/messages/ar.json`,
  ]),
];

describe("product name in UI strings", () => {
  it.each(files)("%s no longer uses the placeholder name", (file) => {
    const text = readFileSync(resolve(src, file), "utf8");
    expect(text).not.toMatch(/Tali'?a|طليعة/);
  });

  it("names the app Tabayyun / تبيُّن", () => {
    expect(en.app.name).toBe("Tabayyun");
    expect(ar.app.name).toBe("تبيُّن");
  });
});
