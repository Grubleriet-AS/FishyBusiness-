// Fixtures for tests/unit/kjorer.test.mjs: the runner's own test. They are red on purpose and are never run with the real tests
// (the runner reads only the files right in tests/unit/).
export default function (t){ t.ok(true, 'grønn'); t.eq(1, 2, 'rød sjekk'); }
