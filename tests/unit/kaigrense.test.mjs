// The places the chart's own depths make too shallow for a boat (steg 289; core/06b-coastports.js innWhy and portGoWhy, 06c-steder.js
// placesNear, 06g-plan2.js p2PlantOk): with the depths on (SJO.on, #dybde2) every size is kept from a place innseiling.json's «dybde» names for
// it, with the reason in both languages, and is sent to the next one instead; without them the coast's boats go everywhere, as before.
export default function (t){
  const K = t.K; K.set('S', K.newState());
  const S = K.get('S'), PORTS = K.get('PORTS'), SJO = K.get('SJO'), INN = K.get('INNSEILING'), on = SJO.on, D0 = INN.dybde, ST0 = INN.steder, ready = K.get('mapReadyAt');
  K.set('mapReadyAt', () => false);
  try {
    const plant = PORTS.find(q => /^m/.test(q.id) && q.mottak), near = kind => K.placesNear(plant.p, kind, 2).map(x => x.pt), [shop, shop2] = near('butikk'), [yard] = near('verft');
    S.boat.type = 'sjark'; S.boat.port = null; INN.dybde = {[plant.id]:{sjark:'kai', kyst21:'grunt'}, [shop.id]:{sjark:'grunt'}, [yard.id]:{pelagisk:'grunt'}}; INN.steder = {[yard.id]:{bunntral:'grunt', pelagisk:'trangt', ringnot38:'bru'}};
    SJO.on = false;
    t.eq(K.innWhy(plant, 'sjark'), null, 'uten sjøkartets dybder går sjarken overalt som før, hva fila enn sier'); t.eq(K.placeWhy(plant, 'kyst21'), null, 'og kystbåten på 21 m');
    t.eq(K.placesNear(plant.p, 'butikk', 1)[0].pt.id, shop.id, 'nærmeste butikk er den samme som før');
    t.ok(/for grunn/.test((K.innWhy(yard, 'bunntral') || [''])[0]), 'havfiskebåtens grense fra før gjelder uten dybdene');
    SJO.on = true;
    const w = K.placeWhy(plant, 'sjark') || ['', '']; t.ok(/for grunt ved kaia her for en dypgang på 1,6 m/.test(w[0]) && /too shallow at the quay here for a draught of 1.6 m/.test(w[1]), 'med dem sier kartplotteren at det er for grunt ved kaia for sjarken, på begge språk', w);
    t.ok(/Innseilingen hit er for grunn for en dypgang på 3,4 m/.test((K.placeWhy(plant, 'kyst21') || [''])[0]), 'og for kystbåten på 21 m at innseilingen er for grunn'); t.eq(K.placeWhy(plant, 'skiff'), null, 'skiffen, som ikke står der, går dit');
    t.eq(K.p2PlantOk(plant), false, 'driftsplanen lander ikke der med sjarken'); S.boat.type = 'skiff'; t.eq(K.p2PlantOk(plant), true, 'men med skiffen'); S.boat.type = 'sjark';
    t.eq(K.placesNear(plant.p, 'butikk', 1)[0].pt.id, shop2.id, '«nærmeste butikk» er den neste, som sjarken kommer inn til');
    S.boat.port = shop.id; t.eq(K.placesNear(plant.p, 'butikk', 1)[0].pt.id, shop.id, 'men ligger hun der alt, er det den hun ligger ved'); S.boat.port = null;
    t.eq(K.innWhy(yard, 'bunntral'), null, 'havfiskebåten: «for grunn» fra de gamle dybdene gjelder ikke når sjøkartet har målt stedet'); t.ok(/for grunn/.test(K.innWhy(yard, 'pelagisk')[0]), 'sjøkartets grunn går foran'); t.ok(/Brua/.test(K.innWhy(yard, 'ringnot38')[0]), 'og brua står');
    // Vangshamn, the home harbour with neither a plant nor a trade place: an ocean vessel the chart keeps out is told as at a yard
    const home = PORTS.find(q => q.id === 'vangshamn'); INN.dybde.vangshamn = {pelagisk:'kai'}; t.ok(/for grunt ved kaia/.test((K.placeWhy(home, 'pelagisk') || [''])[0]), 'Vangshamn, uten handel: havfiskebåten får forklaringen der også'); t.eq(K.placeWhy(home, 'sjark'), null, 'og sjarken går dit');
    SJO.on = false; t.eq(K.placeWhy(home, 'pelagisk'), null, 'og uten dybdene er det som før');
    // a boat that lay at such a place when the depths came on (steg 146): there is no way out of it, so she is moved to the nearest that takes her, and what goes there goes there too
    { const m2 = PORTS.filter(q => q.mottak && q !== plant).sort((a, b) => K.dist(a.p, plant.p) - K.dist(b.p, plant.p)).find(q => !INN.dybde[q.id]), lie = (pid, type) => { K.set('S', K.newState()); const T = K.get('S'); K.ensureFleet(); T.me = T.cur; Object.assign(T.boat, {status:'port', port:pid, berth:'main', type, pos:{...K.portById(pid).p}}); T.boatName = 'Havella'; T.log = []; return T; };
      const ferd = pid => ({wps:[{x:1, y:1, leia:true}, {x:K.portById(pid).p.x, y:K.portById(pid).p.y, port:pid}], idx:0, speed:6});
      SJO.on = false; let T = lie(plant.id, 'sjark'); T.boat.landWait = plant.id; T.ops = {home:plant.id, M:plant.id, land:{mode:'port', port:plant.id}, made:{key:'x'}}; T.draft = ferd(plant.id).wps; K.shallowOut();
      t.eq([T.boat.port, T.ops.home, T.ops.M, T.draft[1].port, T.log.length], [plant.id, plant.id, plant.id, plant.id, 0], 'uten sjøkartets dybder ligger hun der hun lå');
      SJO.on = true; K.shallowOut(); t.eq([T.boat.port, T.boat.pos.x, T.trail[0].port, T.boat.landWait], [m2.id, m2.p.x, m2.id, m2.id], 'med dem ligger hun ved det nærmeste mottaket som tar henne, og leverer der når det åpner');
      t.eq([T.ops.home, T.ops.M, T.ops.land.port, T.ops.made.key, T.draft[1].port, T.draft[1].x], [m2.id, m2.id, m2.id, null, m2.id, m2.p.x], 'driftsplanen og ruta i kartplotteren følger med');
      t.ok(T.log.some(l => /for grunt ved kaia/.test(l.no) && l.no.includes('«Havella» er flyttet til ' + m2.name)) && T.log.every(l => !/undefined|null/.test(l.no + l.en)), 'og loggen sier hvorfor', T.log.map(l => l.no));
      const n = T.log.length; K.shallowOut(); t.eq([T.boat.port, T.log.length], [m2.id, n], 'en gang til endrer ingenting');
      T = lie(plant.id, 'skiff'); K.shallowOut(); t.eq(T.boat.port, plant.id, 'skiffen, som har vann nok, blir liggende');
      T = lie(plant.id, 'sjark'); T.boat.land = {pid:plant.id, until:1e9}; K.shallowOut(); t.eq(T.boat.port, plant.id, 'midt i lossingen: hun blir til den er ferdig'); T.boat.land = null; K.shallowOut(); t.eq(T.boat.port, m2.id, 'og flyttes etterpå');
      T = lie(yard.id, 'pelagisk'); K.shallowOut(); t.ok(T.boat.port !== yard.id && K.portKind(K.portById(T.boat.port)) === 'verft' && !K.placeWhy(K.portById(T.boat.port), 'pelagisk'), 'fra et verft går hun til et verft som tar henne', T.boat.port);
      T = lie(m2.id, 'sjark'); T.boat.status = 'sailing'; T.boat.port = null; T.boat.pos = {x:1, y:1}; T.plan = ferd(plant.id); K.shallowOut(); t.eq([T.plan.wps[1].port, T.plan.wps[1].x, T.plan.alt, T.log.some(l => l.no.includes('Ruta går til ' + m2.name))], [m2.id, m2.p.x, true, true], 'på vei dit: ruta går til det som tar henne, og loggen sier det');
      t.eq([K.yardFor('sjark', plant.id), K.yardFor('skiff', plant.id), K.nearestPort(plant.p, 'sjark').id !== plant.id], [m2.id, plant.id, true], 'et slep og en levering dit ender også der hun får plass');
      // Kystposten and the customers: nothing new to a place she cannot lie at, and what was promised before goes to the nearest that takes her
      T = lie(m2.id, 'sjark'); t.eq([K.turPlants().includes(plant), K.turPlants().includes(m2)], [false, true], 'Kystposten sender henne ikke dit');
      T.turer = {act:[{id:1, k:'best', to:plant.id, p:plant.p}, {id:2, k:'frakt', stage:'go', from:plant.id, to:plant.id, p:plant.p}, {id:3, k:'slep', to:plant.id, p:{x:1, y:1}}]}; T.orders = {offers:[{id:2, port:plant.id}], active:[{id:1, port:plant.id}], done:[], seq:2}; K.shallowOut();
      t.eq([T.turer.act.map(m => m.to), T.turer.act.map(m => m.p.x), T.turer.act[1].from, T.orders.active[0].port, T.orders.offers[0].port], [[m2.id, m2.id, m2.id], [m2.p.x, m2.p.x, 1], plant.id, m2.id, m2.id], 'det du alt har lovt, går til det nærmeste som tar henne; der havaristen ligger, og lasta som er hentet, står');
      t.ok(T.log.some(l => l.no.includes('Oppdraget går til ' + m2.name)), 'og loggen sier det', T.log.map(l => l.no)); T = lie(m2.id, 'skiff'); t.ok(K.turPlants().includes(plant), 'skiffen får oppdrag dit');
      // the crew ask for no call there, and she is not moored there (portFits; 16-helm.js moorAll, 14-crewlife.js errandPick)
      { const at = ty => { T = lie(plant.id, ty); Object.assign(T.boat, {status:'sailing', port:null, pos:{x:plant.p.x + 0.05, y:plant.p.y}}); return [K.moorAll(plant.p, 0.3).some(o => o.id === plant.id), Array.from({length:40}, () => K.errandPick({homePort:plant.id})).some(e => e && e.port === plant.id)]; };
        t.eq([at('sjark'), at('skiff')], [[false, false], [true, true]], 'mannskapet ber ikke om å gå innom der, og hun kan ikke fortøye der; skiffen kan'); SJO.on = false; t.eq(at('sjark'), [true, true], 'og uten dybdene er det som før'); SJO.on = true; }
      // Father's naust by a plant that is too shallow: a quay of its own
      T = lie(plant.id, 'sjark'); T.naust = {port:plant.id}; T.boat.berth = 'naust'; const qf = K.get('quayFace'); K.set('quayFace', (id, w) => w === 'naust' ? {} : qf(id, w)); try { K.shallowOut(); t.eq(T.boat.port, plant.id, 'ved naustet sitt blir hun liggende'); } finally { K.set('quayFace', qf); }
      K.set('S', S); }
  } finally { SJO.on = on; INN.steder = ST0; if (D0 === undefined) delete INN.dybde; else INN.dybde = D0; K.set('mapReadyAt', ready); }
  // the vessels that lie there day and night are the reason (Finnøy, steg 146), and only for the types they shut out
  { const yard = K.placesNear(PORTS.find(q => q.mottak).p, 'verft', 1)[0].pt, d0 = INN.dybde, l0 = INN.ligger, on0 = SJO.on; SJO.on = true; INN.dybde = {[yard.id]:{bunntral:'trangt', pelagisk:'trangt'}}; INN.ligger = {[yard.id]:{bunntral:'trangt'}};
    t.ok(/^Fartøyene som ligger ved kaia her/.test((K.innWhy(yard, 'bunntral') || [''])[0]) && /for trang/.test((K.innWhy(yard, 'pelagisk') || [''])[0]), 'fartøyene ved kaia er grunnen der de er det, ellers innseilingen', [K.innWhy(yard, 'bunntral'), K.innWhy(yard, 'pelagisk')]); INN.dybde = d0; INN.ligger = l0; SJO.on = on0; }
  // the file as it is: every place is one of the game's, every type a boat, every reason one innWhy has words for
  { const V = K.get('VESSELS'), bad = []; for (const [id, o] of Object.entries(INN.dybde || {})) for (const [ty, w] of Object.entries(o)) if (!PORTS.some(q => q.id === id) || !V[ty] || !['kai', 'grunt', 'trangt', 'bru'].includes(w)) bad.push([id, ty, w]);
    // the race up the coast: every checkpoint has a quay that takes each of the coast's boats (09o-kapplop.js lopCpOf: any port within its circle), and the depths shut none to an ocean vessel that the quays did not
    { const L = K.get('LOP'), shut = d => { SJO.on = d; const out = []; for (const c of [L.start, ...L.cps]) for (const ty in V) if (!PORTS.some(q => q.pier && K.kmTrue(q.p, c.p) <= c.r && !K.placeWhy(q, ty))) out.push(c.name + ' ' + ty); return out; };
      K.set('mapReadyAt', () => false); try { const before = shut(false), nei = shut(true).filter(x => !before.includes(x) || V[x.split(' ').pop()].cls !== 'hav'); t.ok(!nei.length, 'kappløpet: dybdene stenger ikke et sjekkpunkt for noen båt' + (nei.length ? ': ' + nei.join(', ') : '')); } finally { SJO.on = on; K.set('mapReadyAt', ready); } }
    // no boat is left without a place to land, to be hauled out or to take fuel (the biggest had no plant at all with the depths on till the way out of Båtsfjord was found, steg 146)
    { SJO.on = true; K.set('mapReadyAt', () => false); const n = {}; try { for (const ty in V){ const open = PORTS.filter(q => (q.mottak || q.havOnly && V[ty].cls === 'hav' || q.sted) && !K.placeWhy(q, ty)), c = f => open.filter(f).length; n[ty] = [c(q => q.mottak || q.havOnly && V[ty].cls === 'hav'), c(q => /verft/.test(q.sted || '')), c(q => q.fuel)]; } } finally { SJO.on = on; K.set('mapReadyAt', ready); }
      const none = Object.entries(n).filter(([, v]) => v.some(k => !k)); t.ok(!none.length, 'hver båt har minst ett mottak, ett verft og ett sted med drivstoff som tar henne', none.length ? none : ['pelagisk', n.pelagisk, 'sjark', n.sjark]); }
    t.eq(JSON.stringify(bad), '[]', 'innseiling.json «dybde»: ' + Object.keys(INN.dybde || {}).length + ' steder, alle kjente'); }
}
