const encoder = new TextEncoder();
const decoder = new TextDecoder("utf-8", {fatal: true, ignoreBOM: true});

function apply(bytes, edit) {
  if (edit.op === "create") {
    if (bytes !== null) throw new Error("Cannot create a present provision");
    return encoder.encode(edit.new);
  }
  if (bytes === null) throw new Error("Cannot edit an absent provision");

  const old = encoder.encode(edit.old);
  const position = edit.op === "omit" ? 0 : edit.pos;
  const end = position + old.length;
  if (!Number.isSafeInteger(position) || position < 0 || end > bytes.length ||
      old.some((byte, i) => byte !== bytes[position + i])) {
    throw new Error(`The old text does not match at UTF-8 byte ${position}`);
  }
  if (edit.op === "omit") {
    if (end !== bytes.length) throw new Error("A repeal must match the whole provision");
    return null;
  }
  if (edit.op !== "splice") throw new Error(`Unknown operation: ${edit.op}`);

  const inserted = encoder.encode(edit.new);
  const result = new Uint8Array(bytes.length - old.length + inserted.length);
  result.set(bytes.subarray(0, position));
  result.set(inserted, position);
  result.set(bytes.subarray(end), position + inserted.length);
  return result;
}

export function versionAt(versions, day) {
  return Object.keys(versions).findLast(date => date <= day) ?? null;
}

function replay(provision, originalDay, day) {
  if (day < originalDay) return null;
  let bytes = provision.original === null ? null : encoder.encode(provision.original);
  let previous = originalDay;
  for (const edit of provision.edits) {
    if (edit.date > day) break;
    if (edit.date < previous) throw new Error(`Out-of-order edit on ${edit.date}`);
    previous = edit.date;
    bytes = apply(bytes, edit);
  }
  return bytes;
}

export function textAt(corpus, id, day, conseil = false) {
  const provision = corpus.provisions[id];
  if (!provision) throw new Error(`Unknown provision: ${id}`);
  let bytes = replay(provision, corpus.original, conseil ? corpus.latest : day);
  if (conseil) {
    for (const adjustment of corpus.edition[id]?.adjustments ?? []) {
      bytes = apply(bytes, adjustment);
    }
  }
  return bytes === null ? null : decoder.decode(bytes);
}

export function currentDocument(corpus) {
  const blocks = [];
  for (const id of corpus.versions[corpus.latest]) {
    const row = corpus.edition[id];
    if (row.label !== null) blocks.push(row.label);
    const text = textAt(corpus, id, corpus.latest, true);
    if (text === null) throw new Error(`Missing Conseil provision: ${id}`);
    blocks.push(text);
  }
  return blocks.join("\n\n") + "\n";
}

export function batches(provision) {
  const dates = new Map();
  for (const edit of provision.edits) {
    if (!dates.has(edit.date)) dates.set(edit.date, []);
    dates.get(edit.date).push(edit);
  }
  return [...dates.entries()].reverse();
}
