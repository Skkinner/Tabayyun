import { readFileSync, readdirSync } from 'node:fs';
import path from 'node:path';
import ts from 'typescript';
import { describe, expect, it } from 'vitest';
import ar from '../messages/ar.json';
import en from '../messages/en.json';

const FEATURE = path.resolve(__dirname, '..');
const APP = path.resolve(__dirname, '../../../app/projects');
const ROOTS = [
  path.join(FEATURE, 'components'),
  path.join(APP, 'new'),
  path.join(APP, '[id]', 'interview'),
  path.join(APP, '[id]', 'problem'),
  path.join(APP, '[id]', 'feasibility'),
  path.join(APP, '[id]', 'report'),
];
const ATTRIBUTES = new Set(['aria-label', 'placeholder', 'title', 'alt', 'label']);
const LETTERS = /[A-Za-z؀-ۿ]/;
const LATIN_ON_PURPOSE = new Set([
  'report.languageEn',
  'feasibility.column.mae',
  'feasibility.column.mape',
  'feasibility.model.xgboost',
  'feasibility.model.autogluon',
  'feasibility.model.lstm',
  'feasibility.model.prophet',
]);

function tsxFiles(folder: string): string[] {
  return readdirSync(folder, { withFileTypes: true }).flatMap((entry) => {
    const full = path.join(folder, entry.name);
    if (entry.isDirectory()) return tsxFiles(full);
    return entry.name.endsWith('.tsx') ? [full] : [];
  });
}

function hardCodedStrings(file: string): string[] {
  const source = ts.createSourceFile(file, readFileSync(file, 'utf8'), ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
  const found: string[] = [];
  const visit = (node: ts.Node) => {
    const line = () => source.getLineAndCharacterOfPosition(node.getStart()).line + 1;
    if (ts.isJsxText(node) && LETTERS.test(node.text)) {
      found.push(`${path.relative(FEATURE, file)}:${line()} text "${node.text.trim()}"`);
    }
    if (
      ts.isJsxAttribute(node) &&
      node.initializer &&
      ts.isStringLiteral(node.initializer) &&
      ATTRIBUTES.has(node.name.getText()) &&
      LETTERS.test(node.initializer.text)
    ) {
      found.push(`${path.relative(FEATURE, file)}:${line()} ${node.name.getText()}="${node.initializer.text}"`);
    }
    ts.forEachChild(node, visit);
  };
  visit(source);
  return found;
}

function flatten(value: unknown, prefix = ''): Record<string, string> {
  const result: Record<string, string> = {};
  if (typeof value === 'string') {
    result[prefix] = value;
    return result;
  }
  for (const [key, child] of Object.entries(value as Record<string, unknown>)) {
    Object.assign(result, flatten(child, prefix ? `${prefix}.${key}` : key));
  }
  return result;
}

function placeholders(text: string): string[] {
  return Array.from(text.matchAll(/\{(\w+)\}/g), (match) => match[1]).sort();
}

describe('No hard-coded strings (5.2.1)', () => {
  it('finds every screen file', () => {
    const files = ROOTS.flatMap(tsxFiles);
    expect(files.length).toBeGreaterThan(30);
  });

  it('has no visible text or labels outside the message files', () => {
    const found = ROOTS.flatMap(tsxFiles).flatMap(hardCodedStrings);
    expect(found).toEqual([]);
  });
});

describe('Arabic pass (5.2.1)', () => {
  const english = flatten(en);
  const arabic = flatten(ar);

  it('has the same keys in English and Arabic', () => {
    expect(Object.keys(arabic).sort()).toEqual(Object.keys(english).sort());
  });

  it('has no empty messages', () => {
    const empty = Object.entries({ ...english, ...arabic })
      .filter(([, text]) => !text.trim())
      .map(([key]) => key);
    expect(empty).toEqual([]);
  });

  it('uses the same placeholders in both languages', () => {
    const different = Object.keys(english).filter((key) => placeholders(english[key]).join() !== placeholders(arabic[key] ?? '').join());
    expect(different).toEqual([]);
  });

  it('writes the Arabic messages in Arabic', () => {
    const latinOnly = Object.entries(arabic)
      .filter(([key, text]) => !/[؀-ۿ]/.test(text) && /[A-Za-z]{3,}/.test(text) && !LATIN_ON_PURPOSE.has(key))
      .map(([key]) => key);
    expect(latinOnly).toEqual([]);
  });
});
