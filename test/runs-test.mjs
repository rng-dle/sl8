// Per-selection text colour: the run maths, and a check that public/note.js carries the same code as src/runs.js. No server needed.
import { readFileSync } from 'node:fs';
import { paintRuns, shiftRuns } from '../src/runs.js';
let failed = 0;
const ok = (c, n) => { console.log((c ? 'ok   - ' : 'FAIL - ') + n); failed += !c; };
const eq = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const part = (f) => { const s = readFileSync(new URL(f, import.meta.url), 'utf8'); return s.slice(s.indexOf('// runs:begin'), s.indexOf('// runs:end')).trim(); };

ok(part('../src/runs.js') === part('../public/note.js'), 'note.js has the same run code as src/runs.js');
ok(eq(paintRuns(undefined, 2, 5, 'red', 'ink'), [[2, 5, 'red']]), 'paint a fresh range');
ok(eq(paintRuns([[2, 5, 'red']], 3, 8, 'blue', 'ink'), [[2, 3, 'red'], [3, 8, 'blue']]), 'painting over part of a run splits it');
ok(eq(paintRuns([[2, 5, 'red']], 5, 8, 'red', 'ink'), [[2, 8, 'red']]), 'touching runs of the same colour merge');
ok(eq(paintRuns([[2, 9, 'red']], 4, 6, 'blue', 'ink'), [[2, 4, 'red'], [4, 6, 'blue'], [6, 9, 'red']]), 'a new colour inside a run cuts it in three');
ok(paintRuns([[2, 5, 'red']], 0, 9, 'ink', 'ink') === undefined, "painting the box's own colour erases the runs");
ok(eq(paintRuns([[2, 5, 'red']], 1, 3, 'ink', 'ink'), [[3, 5, 'red']]), 'erasing part of a run trims it');

ok(shiftRuns(undefined, 'a', 'b') === undefined && eq(shiftRuns([[1, 2, 'red']], 'abc', 'abc'), [[1, 2, 'red']]), 'nothing to shift');
ok(eq(shiftRuns([[6, 11, 'red']], 'hello world', 'oh hello world'), [[9, 14, 'red']]), 'typing before a run moves it');
ok(eq(shiftRuns([[0, 5, 'red']], 'hello world', 'hello big world'), [[0, 5, 'red']]), 'typing after a run leaves it');
ok(eq(shiftRuns([[0, 5, 'red']], 'hello world', 'helloo world'), [[0, 6, 'red']]), 'typing at the end of a run extends it');
ok(eq(shiftRuns([[0, 5, 'red']], 'hello world', 'help me world'), [[0, 7, 'red']]), 'text typed over part of a run takes its colour');
ok(eq(shiftRuns([[0, 5, 'red']], 'hello world', 'hex world'), [[0, 3, 'red']]), 'a replacement that spills past the run end trims it');
ok(eq(shiftRuns([[0, 5, 'red']], 'hello world', 'hexxllo world'), [[0, 7, 'red']]), 'typing inside a run extends it');
ok(eq(shiftRuns([[0, 5, 'red']], 'hello world', 'hlo world'), [[0, 3, 'red']]), 'deleting inside a run shrinks it');
ok(shiftRuns([[0, 5, 'red']], 'hello world', ' world') === undefined, 'deleting the whole run drops it');
ok(shiftRuns([[3, 8, 'red']], 'abcdefghij', 'abXij') === undefined, 'a run swallowed by a replacement is dropped');
ok(eq(shiftRuns([[0, 3, 'red'], [6, 9, 'blue']], 'abcdefghi', 'abcdefghi!'), [[0, 3, 'red'], [6, 10, 'blue']]), 'typing at the very end continues the last colour');
ok(eq(shiftRuns([[0, 3, 'red']], '☐ one', '☑ one'), [[0, 3, 'red']]), 'ticking a checklist box keeps the colour');
process.exit(failed ? 1 : 0);
