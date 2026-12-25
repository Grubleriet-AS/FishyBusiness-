// The Discord listener's door (22.12.2026; supabase/functions/discord-agent/index.ts): only with the agent's token, and with it only
// the ten agent_discord_* functions, with the numbers held inside their bounds and the times as ISO. The function's own source is run here: its two
// imports and Deno.env are swapped for stand-ins, and its few type annotations are taken away here (not by Node's own stripper, which the
// Node 20 of the workflows does not have: the rollout stopped on it). An annotation this does not know leaves a syntax error, so the test is red, never silent.
import { readFileSync, writeFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
export default async function (t){
  const src = readFileSync(join(dirname(fileURLToPath(import.meta.url)), '../../supabase/functions/discord-agent/index.ts'), 'utf8');
  const TOKEN = 'k'.repeat(40), calls = []; let handler = null;
  globalThis.__dc = {env: k => ({FEEDBACK_AGENT_TOKEN: TOKEN, SUPABASE_URL: 'http://x', SUPABASE_SERVICE_ROLE_KEY: 'y'})[k],
    serve: (name, h) => { handler = h; }, createClient: () => ({rpc: async (fn, args) => { calls.push([fn, args]); return {data: fn, error: null}; }})};
  const untyped = s => s.replace(/(\w)\s*:\s*(?:unknown|string|Record<string, unknown>)(?=\s*[,)=;])/g, '$1').replace(/\)!(?=[,)])/g, ')');
  const js = strip(src);
  function strip(s){ return untyped(s.replace(/^import \{ createClient \}.*$/m, 'const createClient = globalThis.__dc.createClient;')
    .replace(/^import \{ serveReported \}.*$/m, 'const serveReported = globalThis.__dc.serve;').replaceAll('Deno.env.get(', 'globalThis.__dc.env(')); }
  t.ok(!/^import /m.test(js), 'the door imports nothing but the client and the error reporter');
  const dir = mkdtempSync(join(tmpdir(), 'dc-')), file = join(dir, 'door.mjs');
  try {
    writeFileSync(file, js); await import(pathToFileURL(file).href);
    const ask = async (body, tok, method = 'POST') => { const r = await handler(new Request('http://x/', {method, headers: tok ? {authorization: 'Bearer ' + tok} : {},
      body: method === 'POST' ? (typeof body === 'string' ? body : JSON.stringify(body)) : undefined})); return [r.status, (await r.json()).ok]; };
    t.eq([await ask({op: 'les'}, null), await ask({op: 'les'}, 'k'.repeat(39)), await ask({op: 'put', funn: [], les: {}}, TOKEN + 'x'), await ask(null, TOKEN, 'GET'), calls.length],
      [[401, false], [401, false], [401, false], [405, false], 0], 'without the token, with a wrong one or with GET the door stays shut and the database is not asked');
    t.eq([await ask({op: 'admin_discord_ut', fid: 1}, TOKEN), await ask('{', TOKEN), await ask({op: 'agent_reply'}, TOKEN), await ask({op: 'admin_discord_set', fid: 1, st: 'no'}, TOKEN), await ask({}, TOKEN), calls.length],
      [[400, false], [400, false], [400, false], [400, false], [400, false], 0], 'with the token: bad JSON and any other operation reach nothing');
    t.eq([await ask({op: 'les'}, TOKEN), await ask({op: 'list', days: 999, lim: 0}, TOKEN), await ask({op: 'list', days: -3, lim: 9999}, TOKEN), await ask({op: 'list'}, TOKEN),
      await ask({op: 'put', funn: [{alvor: 4}], les: {7: {til: '9'}}}, TOKEN), await ask({op: 'put', funn: 'x', les: []}, TOKEN),
      await ask({op: 'dag', fra: '2026-12-21T07:30:00+01:00', til: '2026-12-22T06:30:00Z'}, TOKEN), await ask({op: 'dag', fra: 'i går', til: 7}, TOKEN),
      await ask({op: 'rapport', til: '2026-12-22T06:30:00+01:00'}, TOKEN), await ask({op: 'rapport'}, TOKEN),
      await ask({op: 'kvitter', fra: '2026-12-21T06:30:00+01:00', til: '2026-12-22T06:30:00+01:00'}, TOKEN), await ask({op: 'kvitter', til: 'nå'}, TOKEN),
      await ask({op: 'koe', ids: [7, '9', 'x', 1.5, -2, null]}, TOKEN), await ask({op: 'koe'}, TOKEN),
      await ask({op: 'utfall', fid: 12, hva: 'rettet', nr: 502, ute: '2026-12-23T03:00:00+01:00'}, TOKEN), await ask({op: 'utfall', fid: 12, hva: 'ikke_feil', notat: 'vil ha det annerledes'}, TOKEN),
      await ask({op: 'utfall', fid: '12', hva: 'klynge', klynge: '1a2b3c4d', nr: 'x', ute: 'snart', notat: 5}, TOKEN),
      await ask({op: 'saker', lim: 5000}, TOKEN), await ask({op: 'saker'}, TOKEN),
      await ask({op: 'sak', fids: [7, 9], title: 'Tråler', kind: 'ønske'}, TOKEN), await ask({op: 'sak', fids: 'alle', cid: 4}, TOKEN)], Array(21).fill([200, true]), 'the ten operations answer');
    t.eq(calls, [['agent_discord_les', {}], ['agent_discord_list', {days: 90, lim: 200}], ['agent_discord_list', {days: 1, lim: 500}], ['agent_discord_list', {days: 14, lim: 200}],
      ['agent_discord_put', {funn: [{alvor: 4}], les: {7: {til: '9'}}}], ['agent_discord_put', {funn: null, les: null}],
      ['agent_discord_dag', {fra: '2026-12-21T06:30:00.000Z', til: '2026-12-22T06:30:00.000Z'}], ['agent_discord_dag', {fra: null, til: null}],
      ['agent_discord_rapport', {slutt: '2026-12-22T05:30:00.000Z'}], ['agent_discord_rapport', {slutt: null}],
      ['agent_discord_kvitter', {fra: '2026-12-21T05:30:00.000Z', til: '2026-12-22T05:30:00.000Z'}], ['agent_discord_kvitter', {fra: null, til: null}],
      ['agent_discord_koe', {ogsaa: [7, 9]}], ['agent_discord_koe', {ogsaa: []}],
      ['agent_discord_utfall', {fid: 12, hva: 'rettet', nr: 502, notat: null, ute: '2026-12-23T02:00:00.000Z', kl: null}],
      ['agent_discord_utfall', {fid: 12, hva: 'ikke_feil', nr: null, notat: 'vil ha det annerledes', ute: null, kl: null}],
      ['agent_discord_utfall', {fid: 12, hva: 'klynge', nr: null, notat: null, ute: null, kl: '1a2b3c4d'}],
      ['agent_discord_saker', {lim: 200}], ['agent_discord_saker', {lim: 60}],
      ['agent_discord_sak', {fids: [7, 9], cid: null, title: 'Tråler', kind: 'ønske'}], ['agent_discord_sak', {fids: [], cid: 4, title: null, kind: null}]],
      'each reaches its own agent_discord_* function, the numbers inside their bounds, and what is not a list or an object goes as null for the database to refuse');
  } finally { rmSync(dir, {recursive: true, force: true}); delete globalThis.__dc; }
}
