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
  } finally { SJO.on = on; INN.steder = ST0; if (D0 === undefined) delete INN.dybde; else INN.dybde = D0; K.set('mapReadyAt', ready); }
  // the file as it is: every place is one of the game's, every type a boat, every reason one innWhy has words for
  { const V = K.get('VESSELS'), bad = []; for (const [id, o] of Object.entries(INN.dybde || {})) for (const [ty, w] of Object.entries(o)) if (!PORTS.some(q => q.id === id) || !V[ty] || !['kai', 'grunt', 'trangt', 'bru'].includes(w)) bad.push([id, ty, w]);
    t.eq(JSON.stringify(bad), '[]', 'innseiling.json «dybde»: ' + Object.keys(INN.dybde || {}).length + ' steder, alle kjente'); }
}
