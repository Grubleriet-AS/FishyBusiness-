// leaves a name on globalThis and replaces one that was there; the file after it must see neither (run.mjs runFile)
export default function (t){ globalThis.fmt = String; globalThis.structuredClone = () => 'min'; t.ok(fmt(1.55) === '1.55', 'la igjen fmt og byttet structuredClone'); }
