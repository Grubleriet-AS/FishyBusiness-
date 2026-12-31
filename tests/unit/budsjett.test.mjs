// tools/oppstart/budsjett.mjs (O4, docs/planer/oppstart.md): the start's sizes and the limits build.mjs stops over.
import { sizes, over } from '../../tools/oppstart/budsjett.mjs';

export default function (t){
  const F = [{id:'pic-trebat', bytes:10}, {id:'pic-items', bytes:20}, {id:'glb-trebat', bytes:1000}, {id:'glb-worker', bytes:300}, {id:'glb-sjark', bytes:5000},
    {id:'pic-sjark', bytes:10}, {id:'glb-harbour', bytes:400}, {id:'glb-kv47', bytes:700}, {id:'felt-s', bytes:5}, {id:'fart-r', bytes:6},
    {id:'glb-naust', bytes:9000, ask:1}, {id:'flater', bytes:900, ask:1}];
  const s = sizes(F, 2e6, null);
  t.ok(s.side === 2e6 && s.side_br === null, 'siden, og ingen brotli utenfor appens bygg');
  t.eq(s.for_brevet, 2e6 + 10 + 10 + 1000 + 300 + 5 + 6, 'før brevet: bildene unntatt tingenes, figurene, feltene, fartsgrensene, startbåten');
  t.eq(s.for_3d, 2e6 + 10 + 20 + 1000 + 300 + 10 + 400 + 700 + 5 + 6, 'før 3D-bildet: alt unntatt de andre båttypenes modeller (en modell med eget bilde); kystvaktas har intet bilde og er med, og uten det som hentes først når det trengs (data-ask: byggenes nære modeller, flatene)');
  t.eq(over(s, {side_mb:3, for_brevet_mb:3, for_3d_mb:3}).length, 0, 'innenfor grensene: ingenting');
  t.eq(sizes([...F, {id:'kyst-norge', bytes:3000}, {id:'kyst-ramme', bytes:200}], 2e6, null).for_brevet, s.for_brevet + 3200, 'kystens to pakker er med før brevet: oppstarten venter på dem');
  const o = over(s, {side_mb:1.5, for_3d_mb:3, side_br_mb:0.1});
  t.ok(o.length === 1 && /^side: 2\.00 MB, over the limit of 1\.5 MB$/.test(o[0]), 'over en grense: linja sier hvilken og hvor mye (side_br sjekkes ikke når den er ukjent)');
  t.eq(over(s, {}).length, 0, 'en grense som ikke står i fila, sjekkes ikke');
}
