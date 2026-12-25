// changes a format it was given, leaves a name on globalThis and replaces one that was there; the file after it must see none of it
// (run.mjs runFile)
export default function (t){ globalThis.fmt = String; globalThis.arv = 1; globalThis.structuredClone = () => 'min'; t.ok(fmt(2.5) === '2.5', 'byttet fmt og structuredClone og la igjen arv'); }
