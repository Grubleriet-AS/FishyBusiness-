// The structure quota from a boat of your own (core/09k-market.js mbStructWhy, mbStruct; 10.12.2026, a player on Discord who wanted to buy
// a boat with a right and structure it onto the boat he has; Jonas: «Kjør på med A»: the boat it came from is sold to Kystmegleren in the
// same step). The rules are the quota market's (the same group from 11 m, 10 % less, 20 years, the cap) and the move's and the quick sale's.
export default function (t){
  const K = t.K, {newState, ensureFleet, newVesselObj, vget, PORTS, portServices, HJ, STRUCT, yearH, licExtra, mbStructWhy, mbStruct, mbStructSale, mbStructAdd} = K;
  const S = newState(); K.set('S', S); ensureFleet(); S.me = S.cur; S.cash = 1e6; S.boat.status = 'port';
  const y1 = PORTS.filter(p => portServices(p).verft)[0], H = S.t / 60, y = yearH(H);
  // (one quota length per group from 11 m in HJ: two boats in the same group have the same right's length, h14)
  const G = g => Object.keys(HJ).filter(k => HJ[k].grp === g), A = G('g11')[0], B = G('g11')[0], C = G('g15')[0], U = G('u11')[0];
  const mk = (type, lic) => { const x = newVesselObj(type, y1.id, lic || null); vget(x, 'boat').status = 'port'; return x; };
  const lic = (id, o) => { const l = Object.assign({id, hl:HJ[id].hl, kpk:260, since:y - 3, from:'Ola, Husøy', st:[]}, o || {}); licExtra(l); return l; };
  t.ok(A && B && C && U, 'hjemler i gruppene finnes', [A, B, C, U]);

  // who may: the same group from 11 m, a boat with a right to take it, not the boat you are aboard, in port, nothing in the hold
  const a = mk('kyst15', lic(A, {st:[{id:A, kf:0.2, from:y - 1, until:y + 19}]})), b = mk('kyst15', lic(B)), n = mk('kyst15'), c = mk('kyst15', lic(C));
  t.eq(mbStructWhy({v:a}, {v:b}, H), null, 'en hjemmel i samme gruppe kan struktureres inn på en annen egen båt med hjemmel');
  t.eq(mbStructWhy({v:a}, {v:n}, H), 'nolic', 'ikke inn på en båt uten hjemmel (der flyttes den)');
  t.eq(mbStructWhy({v:a}, {v:c}, H), 'group', 'ikke inn på en hjemmel i en annen lengdegruppe');
  t.eq(mbStructWhy({v:a}, {v:a}, H), 'same', 'ikke inn på samme båt');
  { const me0 = S.me; S.me = a.id; t.eq(mbStructWhy({v:a}, {v:b}, H), 'aboard', 'ikke fra båten du er om bord på'); S.me = me0; }
  { vget(a, 'boat').status = 'sailing'; t.eq(mbStructWhy({v:a}, {v:b}, H), 'sea', 'ikke mens hun er ute'); vget(a, 'boat').status = 'port'; }
  { a.hold = [{sp:'torsk', kg:200}]; t.eq(mbStructWhy({v:a}, {v:b}, H), 'hold', 'ikke med fisk om bord (den er tatt på hjemmelen)'); a.hold = []; }
  { const lb = vget(b, 'lic'), st0 = lb.st; lb.st = [{id:B, kf:HJ[B].kf * (STRUCT.cap.g11 - 1), from:y, until:y + 20}]; licExtra(lb);
    t.eq(mbStructWhy({v:a}, {v:b}, H), 'cap', 'ikke over kvotetaket'); lb.st = st0; licExtra(lb); }
  // (the kontroll 10.12.2026: gear in the sea stops it, as it stops the quick sale, so no set stands on with a boat that is gone; the boat
  // that takes it may not be for sale itself; the price on the button is the krone the sale pays)
  { S.sets = [{vid:a.id, lost:false}]; t.eq(mbStructWhy({v:a}, {v:b}, H), 'gear', 'ikke med redskap i sjøen');
    t.eq(K.mbQuickWhy(a), 'gear', 'hurtigsalget stopper også for redskap i sjøen (den gamle feilen)'); S.sets = []; }
  { vget(b, 'boat').sale = {at:0}; t.eq(mbStructWhy({v:a}, {v:b}, H), 'tolisted', 'ikke inn på en båt som ligger til salgs'); delete vget(b, 'boat').sale; }
  { vget(a, 'boat').sale = {at:0}; t.eq(mbStructWhy({v:a}, {v:b}, H), 'listed', 'ikke fra en båt som ligger til salgs'); delete vget(a, 'boat').sale; }
  { const u1 = mk('sjark', lic(U)), u2 = mk('sjark', lic(G('u11')[1] || U)); t.eq(mbStructWhy({v:u1}, {v:u2}, H), 'group', 'under 11 m struktureres ikke (der gjelder den særlige ordningen)'); }

  // the step: the factor less 10 % and the source's own structure quota on the boat that takes it, the year's catch counted there, the
  // boat it came from sold to Kystmegleren for 90 % of her value without the right
  a.quota = {y, torsk:1500, hyse:200, sei:100}; const qb0 = (vget(b, 'quota') || {}).torsk || 0;
  const add = mbStructAdd(a, H), pr = mbStructSale(a), prWith = K.mbQuick(a), cash0 = S.cash, n0 = S.fleet.length, kf0 = vget(b, 'lic').extra || 0;
  t.ok(Math.abs(add - (HJ[A].kf * 0.9 + 0.2)) < 1e-9, 'det som legges til: kvotefaktoren minus 10 % og strukturkvoten den har (' + add.toFixed(4) + ')');
  const r = mbStruct({v:a}, {v:b}, H), lb = vget(b, 'lic');
  t.ok(r.ok && !S.fleet.includes(a) && S.fleet.length === n0 - 1, 'båten hjemmelen kom fra, er solgt og borte fra flåten', r);
  t.ok(lb.id === B && Math.abs((lb.extra || 0) - kf0 - add) < 1e-9 && lb.st.some(s => s.id === A && Math.abs(s.kf - HJ[A].kf * 0.9) < 1e-9 && s.until === y + STRUCT.years) && lb.st.some(s => Math.abs(s.kf - 0.2) < 1e-9), 'målbåten har strukturkvoten i 20 år, og sin egen hjemmel som før', lb.st);
  t.ok(pr > 0 && pr < prWith && vget(a, 'lic') === null, 'prisen er uten hjemmelen (' + pr + ' mot ' + prWith + ' med), og hjemmelen er ute av henne');
  t.ok(Math.round(S.cash - cash0) === pr && pr > 0, 'pengene for båten kom (' + Math.round(S.cash - cash0) + ' mot ' + pr + ')');
  t.ok(((vget(b, 'quota') || {}).torsk || 0) === qb0 + 1500, 'årets fangst på hjemmelen er regnet på båten som tok den (samme kilo fiskes ikke to ganger)', vget(b, 'quota'));
  t.ok(S.msgs.some(m => /Strukturkvoten er tildelt/.test(m.no)) && S.log.some(e => /Solgte .*Kystmegleren/.test(e.no)), 'Fiskeridirektoratet sier fra, og loggen har salget');
  t.ok(mbStruct({v:a}, {v:b}, H).err, 'en gang til: båten finnes ikke lenger, ingenting skjer');
}
