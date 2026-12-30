// The naust's room as pictures (steg 321, tools/harbour/naustrom.py, ui/09a-rom.js): every state the upgrades can leave the room in has
// six faces, and every face it asks for is a picture that exists. The stove needs the roof (NAUST_UP after), so there are three rooms.
import { existsSync, readdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const ROM = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'src', 'data', 'rom');

export default function (t){
  const K = t.K, asked = new Set(), rooms = new Set();
  for (let i = 0; i < 16; i++){
    const has = k => !!(i >> ['tak', 'ovn', 'benk', 'vegg'].indexOf(k) & 1), N = K.naustRom(has);
    t.ok(['f', 'l', 'r', 'b', 'u', 'd'].every(k => N[k]) && !!N.ild === has('ovn'), 'naustet har seks sider i tilstand ' + i + ', og ild bare med ovnen'); rooms.add(JSON.stringify(N)); for (const k in N) asked.add(N[k]);
  }
  t.ok(rooms.size === 12, 'taket, ovnen, benken og veggen gir tolv ulike rom (ovnen har taket med seg): ' + rooms.size);
  const gone = [...asked].filter(n => !existsSync(join(ROM, n + '.webp'))), extra = readdirSync(ROM).filter(f => /^naust-.*\.webp$/.test(f) && !asked.has(f.slice(0, -5)));
  t.ok(!gone.length, 'alle bildene av naustet finnes' + (gone.length ? ', men ikke ' + gone.join(', ') : '')); t.ok(!extra.length, 'ingen bilder av naustet som ikke brukes' + (extra.length ? ': ' + extra.join(', ') : ''));
}
