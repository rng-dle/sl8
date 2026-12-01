// Per-selection text colour. A text item may carry runs = [[from, to, colour], ...]: sorted, non-overlapping character ranges
// of item.text that use their own colour instead of the item's `c`. The block between the markers is copied verbatim into
// public/note.js; test/runs-test.mjs fails if the two copies drift.
// runs:begin
// Paint [a, b) with colour c (c === base erases). Returns the new runs, or undefined when none are left.
function paintRuns(runs, a, b, c, base) {
  const out = [];
  for (const [x, y, k] of runs || []) {
    if (y <= a || x >= b) out.push([x, y, k]);
    else { if (x < a) out.push([x, a, k]); if (y > b) out.push([b, y, k]); }
  }
  if (c !== base) out.push([a, b, c]);
  out.sort((u, v) => u[0] - v[0]);
  const merged = [];
  for (const r of out) { const l = merged[merged.length - 1]; if (l && l[1] === r[0] && l[2] === r[2]) l[1] = r[1]; else merged.push([...r]); }
  return merged.length ? merged : undefined;
}
// Keep runs attached to the same words when the text changes from `from` to `to`. Typing inside or at the end of a run extends it.
function shiftRuns(runs, from, to) {
  if (!runs?.length || from === to) return runs;
  const m = Math.min(from.length, to.length);
  let p = 0; while (p < m && from[p] === to[p]) p++;
  let s = 0; while (s < m - p && from[from.length - 1 - s] === to[to.length - 1 - s]) s++;
  const q = from.length - s, d = to.length - from.length; // old [p, q) became new [p, q + d)
  const out = [];
  for (const [a, b, c] of runs) {
    const grow = p === q ? a < p && p <= b : a <= p && q <= b;
    const x = grow || a <= p ? a : a >= q ? a + d : q + d;
    const y = grow ? b + d : b <= p ? b : b >= q ? b + d : p;
    if (x < y) out.push([x, y, c]);
  }
  return out.length ? out : undefined;
}
// runs:end
export { paintRuns, shiftRuns };
