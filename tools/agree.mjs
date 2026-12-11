#!/usr/bin/env node
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { currentDocument, textAt, versionAt } from "../site/engine.js";

const root = fileURLToPath(new URL("../", import.meta.url));
execFileSync("python3", ["site/build.py"], {cwd: root, stdio: "inherit"});
const corpus = JSON.parse(readFileSync(new URL("../site/dist/corpus.json", import.meta.url), "utf8"));
const lean = JSON.parse(execFileSync("lake", ["env", "lean", "--run", "tools/ReplayExport.lean"], {
  cwd: root, encoding: "utf8", maxBuffer: 8 * 1024 * 1024,
}));

const iso = day => String(day).replace(/^(\d{4})(\d{2})(\d{2})$/, "$1-$2-$3");
const bytes = text => text === null ? null : Buffer.from(text, "utf8");
const dates = Object.keys(corpus.versions);
assert.deepEqual(dates, lean.versions.map(row => iso(row.day)));

let comparisons = 0;
for (const snapshot of lean.versions) {
  const date = iso(snapshot.day);
  assert.deepEqual(corpus.versions[date], snapshot.order, `Provision order on ${date}`);
  assert.equal(versionAt(corpus.versions, date), date);
  assert.deepEqual(Object.keys(corpus.provisions).sort(), Object.keys(snapshot.bodies).sort());
  for (const [id, text] of Object.entries(snapshot.bodies)) {
    assert.deepEqual(bytes(textAt(corpus, id, date)), bytes(text), `${id} on ${date}`);
    comparisons++;
  }
}
for (const [id, provision] of Object.entries(corpus.provisions)) {
  provision.edits.forEach(edit => assert.ok(dates.includes(edit.date), `Unrecorded date for ${id}`));
}
assert.deepEqual(bytes(currentDocument(corpus)), bytes(lean.current), "Current Conseil edition");

console.log(`Lean and JavaScript agree on ${comparisons.toLocaleString("en")} provision/date pairs, ` +
  `${dates.length} version orders and the full ${Buffer.byteLength(lean.current).toLocaleString("en")}-byte current text.`);
