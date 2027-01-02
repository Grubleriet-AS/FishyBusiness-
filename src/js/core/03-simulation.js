// ===== fleet: each vessel keeps its own state; the company holds the rest. The simulation steps through the vessels one at a
// time and binds S.boat, S.hold, S.crew and the others to the vessel it is working on, so the rest of the code is unchanged. =====
const VKEYS = ['meal', 'sayT', 'boat', 'plan', 'hold', 'crew', 'equip', 'jobs', 'cevt', 'ops', 'lic', 'quota', 'draft', 'draftSpeed', 'draftFull', 'draftDep', 'marks', 'target', 'trail', 'fsess', 'facc', 'fnext', 'fishPlanH', 'workLog', 'clothes', 'tripBuff', 'prep', 'svcTold', 'boatName', 'lastSale', 'restWarn', 'kvRel', 'codWarn', 'lastIceWarn', 'navrows', 'tripOwner', 'pgear', 'cargo', 'team', 'lag', 'kyst'];
function curVessel(){ return S.fleet.find(v => v.id === S.cur) || S.fleet[0]; }
function storeVessel(v){ for (const k of VKEYS) v[k] = S[k]; }
function bindVessel(v){ for (const k of VKEYS) S[k] = v[k]; S.cur = v.id; applyVessel(); }
function ensureFleet(){ if (!S.fleet || !S.fleet.length){ const v = {id:'v1'}; kystMerk(S); storeVessel(v); S.fleet = [v]; S.cur = 'v1'; } else bindVessel(curVessel()); if (!S.fleet.some(v => v.id === S.me)) S.me = S.cur; }
function withVessel(v, fn){ const c = curVessel(); if (v === c) return fn(); storeVessel(c); bindVessel(v); try { return fn(); } finally { storeVessel(v); bindVessel(c); } }
// log lines written while the fleet loop works on a vessel get its name, once the company has more than one
let VTAG = false, VFOL = null;
function onVessel(v, fn){ const was = VTAG, wf = VFOL; if (!VTAG) VFOL = S.cur; VTAG = true; try { return withVessel(v, fn); } finally { VTAG = was; VFOL = wf; } }
// a word on the screen (a toast, a sound) from the simulation is for the vessel the player follows: outside the fleet loop, or the loop
// works on that vessel (VFOL, the vessel bound when the loop began; steg 162, kontrollen 05.12.2026: the fleet loop sets VTAG for every
// vessel, so `!VTAG` kept these words off the screen for your own boat too), and not while the time away is played (LANDQ.away)
const vSeen = () => (!VTAG || S.cur === VFOL) && !(typeof LANDQ !== 'undefined' && LANDQ.away);
function eachVessel(fn){ const was = S.cur; for (const v of S.fleet.slice()) if (!vHalted(v)) try { onVessel(v, () => vesselTry(fn)); } catch (e){ vesselLost(v, was, e); } }
// A fault on one boat never stops the others (Driftsplan 4 D4-1b no. 4; before, a minute that threw took the minute of every boat after her in
// the list, minute after minute, and a payment made just before the fault was made again each time). The cash, the catch and the quota are noted
// before each boat's part. It fails with one of them changed: she is laid at rest at once, so nothing is paid twice. Nothing changed: one
// more try, and at rest if that fails too. The map round her not being in is no fault of hers: she waits for it. At rest (S.boat.halt, in the
// save, so also after the game is closed) she is not played at all until the player starts her (vesselWake: Rederi, the plan's Start or a
// departure). The fault goes to the error list once, with the boat type and what she was doing. soft: a fault that changed nothing is only told,
// for the one who asks has another way to carry her (dynTry)
const VFAIL = new Map(), VFAIL_TOLD = new Set();   // (the boat and the job, its fault that changed nothing, S.t, till that job goes well; what the list has been told: neither saved)
const vHalted = v => { const b = vget(v, 'boat'); return !!(b && b.halt); };
// (it bears a broken save: a hold that is no list, a box that is gone)
function vesselTally(){ let kg = 0, q = 0; for (const x of Array.isArray(S.hold) ? S.hold : []) kg += (x && x.kg) || 0; const Q = S.quota; if (Q) for (const k in Q) if (typeof Q[k] === 'number') q += Q[k]; return [S.cash, kg, q, (S.sales || []).length]; }
function vesselTry(fn, soft){
  const vid = S.cur, was = vesselTally(), job = () => vid + '|' + (fn.name || fn);   // (the job: its name, or its own text, the same each minute)
  try { const r = fn(); if (VFAIL.size) VFAIL.delete(job()); return r; } catch (e){
    const now = vesselTally(), moved = was.some((x, i) => Math.abs((now[i] || 0) - (x || 0)) > 1e-6), F = VFAIL.get(job()), again = F != null && S.t - F >= 0 && S.t - F <= 120;
    vesselTell(vid, e, moved);
    if (!moved && (soft || e && e.pk)) return;   // (e.pk: rcell, 01b-mapdata.js, the pack is on its way)
    if (!moved && !again){ VFAIL.set(job(), S.t); return; }
    VFAIL.delete(job()); vesselHalt();
  }
}
function vesselTell(vid, e, moved, b = S.boat || {}){
  const m = 'Båtens minutt feilet (' + [b.type, b.status, b === S.boat && S.plan && S.plan.opsK, b.gop && b.gop.op, moved ? 'tall endret' : null].filter(Boolean).join(', ') + '):', k = vid + m + (e && e.message);
  if (VFAIL_TOLD.has(k)) return false; if (VFAIL_TOLD.size > 200) VFAIL_TOLD.clear(); VFAIL_TOLD.add(k); console.error(m, e); return true;
}
const haltSays = name => ['Noe gikk galt om bord på «' + name + '». Båten ligger i ro til du starter den igjen under Rederi. Feilen er meldt inn av seg selv.',
  'Something went wrong aboard the «' + name + '». The boat lies at rest until you start it again under Company. The fault has been reported by itself.'];
function vesselHalt(){
  const b = S.boat; b.halt = {t:S.t};   // (in the save, kystfiske_v2: she is still at rest when the game is opened again)
  // (no way on, in the boat model either, dynTry; the boat you follow lets go of your wheel, and taking it again starts her)
  b.v = 0; if (b.dyn) b.dyn.u = b.dyn.v = b.dyn.r = 0; if (S.cur === (VFOL || S.cur) && S.helm && S.helm.on) helmOff();
  const [no, en] = haltSays(S.boatName);
  const o = S.ops; try { if (o && o.on && typeof plan2Stop === 'function'){ plan2Stop(o, 'halt', no, en); return; } } catch (e){ if (o) o.on = false; }
  try { msg(gL('Rederiet', 'The company'), no, en); } catch (e){}
}
// She could not be taken up at all, or the guard itself failed (a save with a part of her gone): the boat you follow is bound again, and she is
// laid at rest where she lies in the fleet, her plan too
function vesselLost(v, was, e){
  if (S.cur !== was) try { bindVessel(vesselById(was)); } catch (x){}
  const b = vget(v, 'boat'), o = vget(v, 'ops'), [no, en] = haltSays(vget(v, 'boatName')), first = vesselTell(v.id, e, false, b || {});
  if (b) b.halt = {t:S.t}; if (o && o.on){ o.on = false; o.stop = {t:S.t, k:'halt', no, en, fix:null}; }
  if (b || first) try { msg(gL('Rederiet', 'The company'), no, en); } catch (x){}
}
// the player starts her again (the bound vessel): she plays from the next minute, and has her one more try anew
function vesselWake(){ const b = S.boat; if (!b || !b.halt) return false; delete b.halt; for (const k of [...VFAIL.keys()]) if (k.startsWith(S.cur + '|')) VFAIL.delete(k); return true; }
// The boat you follow is moved between the minutes too, by the boat model (16b-dyn.js dynTick), and the game's tick asks for it here
// (ui/08-actions.js): at rest it has her not, and a fault in it never stops the clock all the boats go by. On a route the minute step carries
// her instead, with the model off till the next tick; by hand nothing else moves her, so she is laid at rest as for her minute
function dynTry(dt){
  if (!S.boat.halt && vesselTry(() => { dynTick(dt); return true; }, !helmOn())) return;
  DYN.on = false; DYN.b = null; DYN.hold = false; HELM.pace = null;
}
// the parts of the minute that are the player's or the followed boat's own (05-vessels.js step): a fault there stops none of the boats
function stepPart(fn){ try { return fn(); } catch (e){ vesselTell('step', e, false); } }
// a vessel's own field; the bound vessel's live values are in S
function vget(v, k){ return v.id === S.cur ? S[k] : v[k]; }
function vesselById(id){ return S.fleet.find(v => v.id === id) || null; }
// ---- fleet rules (deltakerforskriften, J-30-2026): the company can have one vessel in the open group, and none there if it owns a
// vessel in the closed group. In the open group the owner must be aboard as skipper; S.me is the vessel you are aboard. ----
function openVesselId(){ if (S.fleet.some(v => vget(v, 'lic'))) return null; const v = S.fleet.find(x => (VESSELS[vget(x, 'boat').type] || {}).len < 11); return v ? v.id : null; }
// a waypoint where the boat stops: a port, fishing hours, or work with passive gear (set or haul)
function wpStop(w){ return !!(w.port || w.fish > 0 || w.act); }
function meAboard(){ return !S.me || S.me === S.cur; }
// the toast when a boat with nobody aboard is told to go: with you aboard another of your boats, it says which one and how to change
// (tilbakemelding #102: the player thought the skipper was aboard)
function noCrewText(){ const v = !meAboard() && typeof vesselById === 'function' ? vesselById(S.me) : null, n = v ? vget(v, 'boatName') : '';
  return n ? ['Båten har ikke mannskap. Du er om bord på «' + n + '». Gå om bord på denne i Rederi-appen, eller mønstre på folk.', 'The boat has no crew. You are aboard the «' + n + '». Go aboard this one in the Company app, or sign on hands.']
    : ['Båten har ikke mannskap. Uten deg om bord trenger den folk.', 'The boat has no crew. Without you aboard it needs hands.']; }
// what the bound vessel may land of cod, haddock and saithe: 'lukket' with a closed-group right, 'open' on the open-group vessel when
// the owner was aboard for the trip, otherwise 'none': bycatch only (J-30-2026 § 35)
function access(){ return RB.kvote.adgang(); }
function accessNo(){ if (S.lic) return 'lukket'; return S.cur === openVesselId() && S.tripOwner !== false ? 'open' : 'none'; }
const BYCATCH = {share:0.1, cod:2000};
function vesselValue(v){ const b = vget(v, 'boat'), eq = vget(v, 'equip') || {}; return Math.round(VESSELS[b.type].price * 0.7 + (eq.motor90 ? EQUIP.motor90.price * 0.5 : 0) + licValue(vget(v, 'lic')) * 0.95); }
// a vessel added to the fleet: default state, in port with 40 % fuel; the bigger boats come with a plotter and VHF
// a vessel's id is never given twice (steg 148b, T3): the next number is over every id the company has had. Before, it was the highest in
// the fleet plus one, so a boat bought after the highest was sold took her id, and with it what is kept under it: her tax value
// (S.saldo), the Greenland halibut landed this year (S.bkq.v) and her landings (S.sales). S.vseq is the highest number given; a save
// from before it is read from the fleet and from what is kept by id
const vesselNo = id => +String(id).slice(1) || 0;
function vesselSeq(){
  let n = S.vseq || 0;
  for (const x of S.fleet || []) n = Math.max(n, vesselNo(x.id));
  for (const k in (S.saldo || {})) n = Math.max(n, vesselNo(k));
  for (const k in ((S.bkq && S.bkq.v) || {})) n = Math.max(n, vesselNo(k));
  for (const x of S.sales || []) if (x.v) n = Math.max(n, vesselNo(x.v));
  return S.vseq = n + 1;
}
// a vessel leaves the company (sold): what was kept under her id goes with her. The landings (S.sales) are history and stay
function vesselGone(v){
  S.vseq = Math.max(S.vseq || 0, vesselNo(v.id));
  if (S.saldo) delete S.saldo[v.id]; if (S.bkq && S.bkq.v) delete S.bkq.v[v.id]; if (S.mobScan) delete S.mobScan[v.id];
}
const VNAMES = ['Kystværing', 'Nordlys', 'Vestfjord', 'Nordkyn', 'Havglimt', 'Skreien', 'Fjordbris', 'Straumen', 'Hekkingen', 'Kvitskjær'];
function newVesselObj(type, pid, lic){
  const d = newState(), V = VESSELS[type], p = portById(pid).p, n = vesselSeq(), v = {id:'v' + n};
  for (const k of VKEYS) v[k] = d[k]; kystMerk(v);   // (the coast she is bought on, core/01f-land.js)
  Object.assign(v.boat, {type, pos:{x:p.x, y:p.y}, port:pid, fuel:V.fuelCap * 0.4});
  v.trail = [{x:p.x, y:p.y, port:pid}]; v.lic = lic || null;
  for (const k of VESSELS[type].std || []) v.equip[k] = true;
  const used = S.fleet.map(x => vget(x, 'boatName'));
  v.boatName = VNAMES.find(nm => !used.includes(nm)) || 'Båt ' + n;
  S.fleet.push(v); if (!S.owned.includes(type)) S.owned.push(type);
  loreNewBoat(v.boatName);   // the yard lays a coin under the mast
  return v;
}
// ---- the yard's rebuilds, per boat (S.boat; the user's list 04.10.2026): a bigger hold in three steps, the last doubling it (more
// boxes, a longer hold: the weight shows in her stability and speed), priced on the boat's price
const HOLDUP = [{x:1.2, pc:0.03, h:8}, {x:1.4, pc:0.06, h:16}, {x:1.7, pc:0.10, h:32}];   // tuned down 08.10.2026 (was 1.25, 1.6, 2.0); not for the ocean vessels, whose tanks are fixed
const holdX = b => b && b.holdLv ? HOLDUP[b.holdLv - 1].x : 1;
const upPrice = (pc, min) => Math.max(min || 5000, Math.round(VESSELS[S.boat.type || 'skiff'].price * pc / 1000) * 1000);   // (min: a step's own floor, the machines)
// the engine: a bigger one from the yard in two steps (+20 % and +40 % power; inboard engines, the outboard skiff has the 90 hp
// outboard instead), and the speed boosts sold in the Trim app (diesel engines; real money later, a test now). The power's gain in
// speed: a planing hull its square root, a displacement hull its cube root but held under +12 % by its hull speed. The effects of the
// boosts are our proposal (the user named them, not their effects): power +10 %, +8 % and +12 %, a tenth more acceleration each
// a bigger engine (Jonas 08.10.2026): +10 % and +20 % power, so a tenth or a fifth of the speed at most; it drinks more and the engine
// service costs more (svc), so it saves nothing the Trim boosts (+50 to +100 %) do. What it gives is a lasting, modest gain.
const ENGUP = [{p:0.1, pc:0.06, h:12, svc:1.2}, {p:0.2, pc:0.11, h:24, svc:1.5}];
// the propeller (OPP3 of docs/planer/oppgraderinger.md; Jonas 07.11.2026: «propellene må også gi en reell økning i farten på båten, men
// ikke så mye at det blir uattraktivt å kjøpe trim-boost for ekte penger», «nivåene burde være fra 10-30% økning», and on the hull speed
// «Ja, skill på dem som du foreslo»): a better propeller from the yard in three steps, per boat (b.propLv; a save without the field has
// none), not on an outboard (the skiff has the 90 hp outboard) and not on the ocean vessels. Each step is its whole gain over the boat's
// own (principle 1): top and cruising speed (pl planing, dp displacement), the burn (fuel, off) and the acceleration (acc); the price a
// share of the boat's price with a floor (pc, min)
const PROPUP = [{pl:0.10, dp:0.05, fuel:0.05, acc:0.05, pc:0.02, min:2500, no:'Polert propell med justert stigning', en:'Polished propeller, pitch adjusted'},
  {pl:0.20, dp:0.10, fuel:0.10, acc:0.10, pc:0.04, min:4000, no:'Ny propell tilpasset båten', en:'A new propeller matched to the boat'},
  {pl:0.30, dp:0.15, fuel:0.15, acc:0.15, pc:0.07, min:6500, no:'Skreddersydd propell for skrog og motor', en:'A propeller made for her hull and engine'}];
const propFits = V => !!V && !V.outboard && V.cls !== 'hav';
const propLvOf = b => b && propFits(VESSELS[b.type || 'skiff']) ? clamp(Math.round(+b.propLv || 0), 0, PROPUP.length) : 0;
const propSpeed = (st, planing) => st ? (planing ? st.pl : st.dp) : 0;
// the speed as a sum, never a product (Jonas 07.11.2026, point 7: «Om det står 10% økning feks, så betyr det at økningen er 10% opp fra
// grunnnivået båten eller utstyret hadde»): the propeller, the yard's engine (speedOfPower − 1) and a trim (T.x − 1) each add their share
// of the boat's own top speed, so a trim gives the same knots with or without a propeller and «dobbel fart» is double the boat's own.
// sp: top and cruising speed, acc: acceleration, fuel: the burn's share (+0.4 per share of power, less the propeller's). V: the boat as
// she is before them (VESSELS with the equipment's boosts), T: the trim on (BOOSTS) or null
function speedSum(b, V, T){
  const lv = propLvOf(b), st = lv ? PROPUP[lv - 1] : null, P = powerX(b), eng = b.engLv && !V.outboard ? ENGUP[b.engLv - 1].p : 0, t = T ? T.x - 1 : 0;
  return {sp:propSpeed(st, V.planing) + (speedOfPower(P, V.planing) - 1) + t, acc:(st ? st.acc : 0) + 0.3 * eng + t, fuel:0.4 * (P - 1) - (st ? st.fuel : 0)};
}
const svcCostOf = b => { const V = VESSELS[b.type || 'skiff']; return Math.round(V.svcCost * (b.engLv && !V.outboard ? ENGUP[b.engLv - 1].svc : 1)); };
// the rest of the yard's upgrades, all about the boat itself (never the fishing gear), each in steps, priced as a share of the boat's
// price (upPrice) and fitted by what the boat has: cabins, galley and drying room only where there are bunks (berths), the hold and
// insulation not for the ocean vessels, a stabiliser from 9 m and the gyro from 25 m. b.upg = {key: step}. fx: what the step does.
const UPGS = {
  cabin:{no:'Lugarer', en:'Cabins', fit:V => V.berths > 0, d:['Bedre køyer, madrasser og skott. Mannskapet blir ikke så fort sliten på sjøen, og hviler bedre i pausene.', 'Better bunks, mattresses and bulkheads. The crew tire more slowly at sea and rest better in the breaks.'],
    steps:[{pc:0.03, h:8, no:'Bedre køyer', en:'Better bunks', fat:0.92}, {pc:0.06, h:16, no:'Lugarer med skott', en:'Cabins with bulkheads', fat:0.85}, {pc:0.10, h:24, no:'Egne lugarer', en:'Separate cabins', fat:0.78}]},
  galley:{no:'Messe og bysse', en:'Mess and galley', fit:V => V.berths > 0 && !(V.fac.galley === 'bysse' && V.fac.mess), d:['Større bysse og en ordentlig messe. Maten går fortere å lage, og mannskapet trives bedre om bord.', 'A larger galley and a proper mess. Meals are cooked faster and the crew are happier aboard.'],
    steps:[{pc:0.02, h:8, no:'Større bysse', en:'A larger galley', cook:24, mood:2}, {pc:0.04, h:16, no:'Messe', en:'A mess', cook:18, mood:4}, {pc:0.07, h:24, no:'Messe og kjøkken', en:'Mess and kitchen', cook:12, mood:6}]},
  dry:{no:'Tørkerom og bad', en:'Drying room and shower', fit:V => V.berths > 0 && !V.fac.dry, d:['Tørkerom for oljehyre og et bad. Mannskapet fryser mindre når det er kaldt og vått, og kommer varmere ut av vakten.', 'A drying room for oilskins and a shower. The crew feel the cold and wet less and come off watch warmer.'],
    steps:[{pc:0.02, h:8, no:'Tørkerom', en:'Drying room', cold:0.85}, {pc:0.04, h:16, no:'Tørkerom og bad', en:'Drying room and shower', cold:0.7}]},
  // (a hold to insulate: not the open boats' boxes on deck, not the freezer and RSW ships; schema v2, 17.10.2026)
  insul:{no:'Isolert lasterom', en:'Insulated hold', fit:V => V.hold.kind === 'rom', d:['Isolasjon i lasterommet. Isen holder lenger, så du bruker mindre is per kilo fisk.', 'Insulation in the hold. The ice lasts longer, so you use less ice per kilo of fish.'],
    steps:[{pc:0.02, h:8, no:'Isolasjon', en:'Insulation', ice:0.85}, {pc:0.04, h:16, no:'Kjølt lasterom', en:'A chilled hold', ice:0.7}]},
  tank:{no:'Større drivstofftank', en:'A larger fuel tank', fit:V => !V.outboard && V.cls !== 'hav', d:['Ekstra tank. Lengre rekkevidde mellom bunkringene.', 'An extra tank. A longer range between refuellings.'],
    steps:[{pc:0.015, h:8, no:'Ekstra tank', en:'An extra tank', x:1.25}, {pc:0.03, h:16, no:'Stor tank', en:'A large tank', x:1.5}]},
  stab:{no:'Stabilisering', en:'Stabilisation', fit:V => V.len >= 9, d:['Slingrekjøl og, på de store båtene, gyrostabilisator. Båten mister mindre fart i sjø, og mannskapet har det bedre i dårlig vær.', 'Bilge keels and, on the big boats, a gyro stabiliser. The boat loses less speed in a sea and the crew cope better in bad weather.'],
    steps:[{pc:0.025, h:12, no:'Slingrekjøl', en:'Bilge keels', sea:0.9}, {pc:0.06, h:24, no:'Gyrostabilisator', en:'Gyro stabiliser', sea:0.78, minLen:25}]},
  // the machines (Jonas 17.10.2026: only on boats over 14.99 m; the ocean vessels have theirs in the factory, VESSELS gutMachine and
  // iceMaker): a gutting machine takes 600 kg an hour with one person feeding it, an ice machine makes 1,500 kg of ice a day at sea
  gut:{no:'Sløyemaskin', en:'Gutting machine', fit:V => V.len > 14.99 && V.cls !== 'hav' && !V.gutMachine, d:['Sløyemaskin på dekk. Én person mater den, og den tar 600 kg i timen. Fisken holder samme kvalitet som for hånd.', 'A gutting machine on deck. One person feeds it, and it takes 600 kg an hour. The fish keep the same quality as by hand.'],
    steps:[{pc:0.06, min:350000, h:24, no:'Sløyemaskin', en:'Gutting machine', gut:600}]},
  ice:{no:'Ismaskin', en:'Ice machine', fit:V => V.len > 14.99 && V.cls !== 'hav' && !V.iceMaker, d:['Ismaskin om bord. Lager 1 500 kg is i døgnet på sjøen, så isen ikke tar slutt på lange turer. Is ved kai er fortsatt billigere.', 'An ice machine aboard. Makes 1,500 kg of ice a day at sea, so the ice does not run out on long trips. Ice at the quay is still cheaper.'],
    steps:[{pc:0.05, min:300000, h:24, no:'Ismaskin', en:'Ice machine', maker:1500}]}
};
const upgLv = (b, k) => (b && b.upg && b.upg[k]) || 0;
const upgNext = (b, k) => { const U = UPGS[k], V = VESSELS[(b || S.boat).type || 'skiff'], st = U.steps[upgLv(b, k)]; return U.fit(V) && st && (!st.minLen || V.len >= st.minLen) ? st : null; };
// Trim (Jonas 05.10.2026): more speed for the boat for a while, sold for real money, the time in game hours. One at a time on a boat
// (a new one takes the place of the one on, b.trim {k, t0}). x: top and cruising speed. On every boat, also one with an outboard
// (Jonas 11.11.2026: «Trim-boost skal fungere på alle båter uavhengig om det er diesel eller bensin. Spilleren betaler for fart og skal
// da få det de betaler for»; until then diesel engines only, and the outboard skiff had no trim to buy).
// The price ladder (Jonas 16.11.2026: Laksebaronen sells its 79 kr booster the most, and the players ask for dearer ones; «Kjør på med det
// du foreslo»): one effect, four lengths, the same prices on every kind, so the cards are easy to compare. Raised the same evening (Jonas:
// «Laksebaronen selger boostere som bare varer 8 timer til 79kr stykk, og det selger som hakka møkk»; «Vi må ikke bli for billige»;
// «Greit, kjør det ut»): 2 / 8 / 24 hours and 3 days for 29 / 79 / 149 / 299 kr, about 10 kr an hour for 8 hours as Laksebaronen, less
// an hour the longer, and still under what the hop costs for the same time saved (core/06j-hopp.js HOP). Turbotrim is
// double speed; h is game hours (24 = 4 real hours). The three of before (old) stay for the grants already bought and are no longer sold.
// g is the kind: two of the same kind add their hours, another takes the place (trimSet, boostBack).
const BOOSTS = {t2:{x:2, h:12, nok:29, g:'x2', no:'Turbotrim, 2 timer', en:'Turbo tune, 2 hours'}, t8:{x:2, h:48, nok:79, g:'x2', no:'Turbotrim, 8 timer', en:'Turbo tune, 8 hours'},
  t24:{x:2, h:144, nok:149, g:'x2', no:'Turbotrim, 24 timer', en:'Turbo tune, 24 hours'}, t72:{x:2, h:432, nok:299, g:'x2', best:true, no:'Turbotrim, 3 døgn', en:'Turbo tune, 3 days'},
  pump:{x:1.5, h:24, nok:29, old:true, no:'Justert dieselpumpe', en:'Tuned injection pump'}, ic:{x:1.75, h:48, nok:39, old:true, no:'Ladeluftkjøling', en:'Charge air cooling'}, turbo:{x:2, h:72, nok:49, old:true, g:'x2', no:'Økt turbotrykk', en:'Higher boost pressure'}};
const boostKind = k => (BOOSTS[k] && BOOSTS[k].g) || k;
const canBoost = V => !!V;
// (until: the end, game minutes; a trim from before it was kept ends at t0 + its hours)
// The trim is the fleet's (Jonas 16.11.2026: «disse boosterne ikke er linket opp mot et spesifikt fartøy … En speedboost fungerer på alle,
// selv båter som går på driftsplan»): S.trim, as Skippertak's S.skip, read for every vessel as the fleet loop binds her (applyVessel).
// A save from before has it on one boat (b.trim): that one goes on till it ends.
// (the one running first: an old save's trim on one boat, still running beside a fleet trim that has run out, is not hidden by it)
const trimRecUntil = r => r.until != null ? r.until : r.t0 + BOOSTS[r.k].h * 60;
const trimRec = b => { const f = S.trim && BOOSTS[S.trim.k] ? S.trim : null, o = b && b.trim && BOOSTS[b.trim.k] ? b.trim : null;
  return f && S.t < trimRecUntil(f) ? f : o && S.t < trimRecUntil(o) ? o : f || o; };
const trimUntil = b => { const r = trimRec(b); return !r ? -Infinity : trimRecUntil(r); };
const trimOn = b => { const r = trimRec(b), T = r && BOOSTS[r.k]; return T && S.t < trimUntil(b) ? T : null; };
const trimLeft = b => trimOn(b) ? (trimUntil(b) - S.t) / 60 : 0;   // game hours
// the route's speed follows a trim that comes on or runs out (Jonas 06.11.2026: «Det skal ikke være nødvendig med refresh etter kjøp av
// noen typer boost»): the speed chosen on the slider is knots, and Autonav and the minute step hold her under it, so a trim bought on
// a route set at the old top speed or at cruise gave nothing until the slider was moved. v0 is the top speed before applyVessel: the
// running plan's speed and the next route's are scaled by the new over the old, so the slider keeps its place (full stays full)
function trimRescale(v0){
  const v1 = BOAT.vmax; if (!(v0 > 0) || !(v1 > 0) || Math.abs(v1 / v0 - 1) < 0.005) return;
  const sc = x => Math.max(2, Math.round(x * v1 / v0 * 10) / 10);
  if (S.plan && S.plan.speed > 0 && !S.plan.full) S.plan.speed = sc(S.plan.speed);   // (full ones are speedPin's)
  if (S.draftSpeed > 0 && !S.draftFull) S.draftSpeed = sc(S.draftSpeed);
}
// the trim is the fleet's (16.11.2026): when it comes on or goes, the route speed of every boat follows, not only the one aboard (a boat
// of the fleet on a route set in knots got nothing of a trim bought while another was aboard)
function trimFleet(change){
  const c = S.fleet && S.fleet.length ? curVessel() : null, others = (S.fleet || []).filter(v => v !== c), v0s = others.map(v => withVessel(v, () => BOAT.vmax)), v0 = BOAT.vmax;
  change(); applyVessel(); trimRescale(v0); others.forEach((v, i) => withVessel(v, () => trimRescale(v0s[i])));
}
// a trim on the boat aboard (S.boat; the shop gives it inside withVessel for the boat it was bought for), and one that has run out
// The same kind as the one on adds its hours to it (06.11.2026: no paid time lost, as Skippertak); another kind takes its place, which
// the Trim app asks about first (phone/14-act.js trimPend). Returns 'ext' when it was added, 'new' when it came on
function trimSet(k){
  const b = S.boat, B = BOOSTS[k]; if (!B) return null;
  if (trimOn(b) && boostKind(trimRec(b).k) === boostKind(k)){ const u = trimUntil(b) + B.h * 60; S.trim = Object.assign({}, trimRec(b), {until:u}); delete b.trim; return 'ext'; }   // (the same kind, another length: added)
  const t0 = boostT(); trimFleet(() => { S.trim = {k, t0, until:t0 + B.h * 60}; delete b.trim; }); return 'new';   // (from the world's minute: boostT)
}
// ---- a bought boost given again to a save that went on without it (HS3, 11.11.2026, docs/planer/haill-saldo.md; ui/10i-shop.js shopBack) ----
// The game minute a grant was delivered: the server's done_at on the one clock (as worldTf, 01-world.js; done_at is the server's own
// time, so the device's clock error is not in it). Without the world clock (a local test server, its own clock from 0) it is the
// real time since then taken from the game's minute now
function backT(doneMs, nowMs, t, world){ return world ? (doneMs - WORLD_T0) * GAME_RATE / 60000 : t - (nowMs - doneMs) * GAME_RATE / 60000; }
// The boost as it stands when the grants the save does not have are put back, as if each came on when it was delivered. on: the one in
// the save now ({k, t0, until}, game minutes) or null; list: [{k, h, at}] in the order they were delivered (at: backT, h: game hours);
// stack: every kind adds to the one on (Skippertak), else only the same kind does and another kind takes its place (trim, trimSet).
// The end is max(the end of the one on, delivered) + its hours: never longer than what was bought, and two after each other end where
// they did when they were bought. One delivered before the one on came on is laid in before it (the hours it still had then are
// carried), and a trim of another kind delivered before the one on is left out: the one on took its place. The caller gives nothing
// when the end has passed
function boostBack(on, list, stack){
  let c = on && on.until != null ? {k:on.k, t0:on.t0 != null ? on.t0 : on.until, until:on.until} : null;
  for (const g of list || []){
    if (!g || !(g.h > 0) || !isFinite(g.at)) continue;
    const m = g.h * 60;
    if (!c || (!stack && boostKind(c.k) !== boostKind(g.k) && c.t0 <= g.at)) c = {k:g.k, t0:g.at, until:g.at + m};
    else if (!stack && boostKind(c.k) !== boostKind(g.k)) continue;
    else if (c.until <= g.at) c = {k:g.k, t0:g.at, until:g.at + m};   // (the one on had run out before it: a new one, from its own delivery)
    else if (c.t0 <= g.at) c = {k:stack ? g.k : c.k, t0:c.t0, until:c.until + m};
    else c = {k:c.k, t0:g.at, until:Math.max(g.at + m, c.t0) + (c.until - c.t0)};
  }
  return c;
}
// the trim put back on the boat aboard with the end it had (inside withVessel for the boat it was bought for)
function trimBack(c){
  const b = S.boat; if (!c || !BOOSTS[c.k]) return false;
  trimFleet(() => { S.trim = {k:c.k, t0:c.t0, until:c.until}; delete b.trim; }); return true;
}
// The ids of the grants the game has given (S.shopGiven) were the last 200; a grant delivered within a week can now come again from the
// server (shop_pending, held), so an id must be kept as long as the server can list it: S.shopAt[id] is when the server last listed it
// (or when it was given), and an id goes after `days` days. S.shopGiven stays a list of plain ids, so a save from before and a page
// from before read it as they did. An id with no time (a save from before HS3) gets its time now. Returns the ids kept
function givenKeep(ids, at, now, days){
  const lim = now - (days || 8) * 864e5, out = [];
  for (const id of ids || []){ if (at[id] == null || at[id] > now) at[id] = now; if (at[id] > lim) out.push(id); }
  const has = new Set(out.map(String)); for (const k of Object.keys(at)) if (!has.has(k)) delete at[k];
  return out;
}
// what a trim given says (the log, the confirmation of a purchase): on for its hours, or added to the one on
function trimWords(k, how){
  const B = BOOSTS[k], left = trimOn(S.boat) ? Math.round((trimUntil(S.boat) - boostT()) / 60) : 0, v = fmt(BOAT.vmax, 1), n = (S.fleet || []).length;
  const on = n > 1 ? ['hele flåten (' + n + ' båter)', 'the whole fleet (' + n + ' boats)'] : ['«' + (S.boatName || '') + '»', 'the «' + (S.boatName || '') + '»'];   // (the fleet's, 16.11.2026)
  return how === 'ext' ? {no:B.no + ' på ' + on[0] + ' er forlenget med ' + B.h + ' timer: ' + left + ' timer igjen. Toppfart ' + v + ' knop.', en:B.en + ' on ' + on[1] + ' is extended by ' + B.h + ' hours: ' + left + ' hours left. Top speed ' + v + ' knots.'}
    : {no:B.no + ' er på ' + on[0] + ' i ' + B.h + ' timer. Toppfart nå ' + v + ' knop.', en:B.en + ' is on ' + on[1] + ' for ' + B.h + ' hours. Top speed now ' + v + ' knots.'};
}

// the fleet's trim ends; an old one on the boat goes too, unless it still has paid time left (a save from before 16.11.2026). at: the
// game minute it ends at, when that is not S.t (the hop's dry run, core/06j-hopp.js, runs the minutes with the clock standing still)
function trimEnd(at){ const o = S.boat.trim, t = at != null ? at : S.t; trimFleet(() => { delete S.trim; if (!(o && BOOSTS[o.k] && t < trimRecUntil(o))) delete S.boat.trim; }); }
const trimStop = trimEnd;
function powerX(b){ const V = VESSELS[b.type || 'skiff']; return 1 + (b.engLv && !V.outboard ? ENGUP[b.engLv - 1].p : 0); }
const speedOfPower = (P, planing) => planing ? Math.sqrt(P) : Math.min(1.12, Math.cbrt(P));
// every key a vessel type or a piece of equipment's boost can give BOAT (made once, applyVessel)
let BOAT_KEYS = null;
function applyVessel(){
  const b = S.boat, Vt = VESSELS[b.type || 'skiff'];
  // (a key the type before left, a switch in the fleet: back to what a fresh load of this type gives, the skiff's or none, before the type
  // goes on; DP3-4 16.11.2026: the autoliner after the snow crab vessel kept its pots, tanks, ice class and provisions)
  if (!BOAT_KEYS){ BOAT_KEYS = new Set(); for (const ty in VESSELS) for (const k in VESSELS[ty]) BOAT_KEYS.add(k); for (const k in EQUIP) if (EQUIP[k].boost) for (const j in EQUIP[k].boost) BOAT_KEYS.add(j); }
  for (const k of BOAT_KEYS) if (!(k in Vt)){ if (k in VESSELS.skiff) BOAT[k] = VESSELS.skiff[k]; else delete BOAT[k]; }
  Object.assign(BOAT, Vt);
  reqFill(S.equip, b.type || 'skiff');   // the gear the rules ask for is always aboard (V6 A, Ø11.5)
  for (const k in EQUIP) if (EQUIP[k].boost && S.equip && S.equip[k] && equipFits(k, b.type || 'skiff')) Object.assign(BOAT, EQUIP[k].boost);
  BOAT.fuelK = fuelKOf(BOAT);   // the boat burns BOAT.lph at cruising speed, with the engine the boosts gave her
  // the hold: an open boat's is her tubs (core/07f-kar.js, TUB_KG each, one more for each of the yard's steps), the rest grow by HOLDUP
  const V0k = VESSELS[b.type || 'skiff'];
  if (V0k.kar){ const n = karN(b.type || 'skiff', b.holdLv); BOAT.karN = n; BOAT.holdCap = n * TUB_KG; BOAT.iceCap = Math.round(V0k.iceCap * n / V0k.kar.n); }
  else { const hx = holdX(b); BOAT.karN = 0; BOAT.holdCap = Math.round(BOAT.holdCap * hx); BOAT.iceCap = Math.round(BOAT.iceCap * hx); }
  // the yard's other upgrades (UPGS): what they change for the crew and the boat
  const fx = {}; for (const k in UPGS){ const lv = upgLv(b, k); if (lv && UPGS[k].fit(VESSELS[b.type || 'skiff'])) Object.assign(fx, UPGS[k].steps[lv - 1]); }
  BOAT.fx = fx; if (fx.x) BOAT.fuelCap = Math.round(BOAT.fuelCap * fx.x); if (fx.sea) BOAT.sea *= fx.sea; BOAT.svcCost = svcCostOf(b);
  const V0 = VESSELS[b.type || 'skiff']; BOAT.gutMachine = V0.gutMachine || fx.gut || 0; BOAT.iceMaker = V0.iceMaker || fx.maker || 0;   // the machines: the boat's own, or the yard's (UPGS gut, ice)
  // the propeller, the engine and a trim as one sum of the boat's own numbers (speedSum), worked out once
  const P = powerX(b), T = canBoost(BOAT) && trimOn(b), X = speedSum(b, BOAT, T);
  BOAT.vmax *= 1 + X.sp; BOAT.vcruise *= 1 + X.sp; BOAT.accel *= 1 + X.acc; BOAT.fuelK *= 1 + X.fuel; if (P > 1) BOAT.hp = Math.round(BOAT.hp * P);
  b.fuel = Math.min(b.fuel, BOAT.fuelCap); b.ice = Math.min(b.ice, BOAT.iceCap);
  speedPin();
}
// «Full fart» (Jonas 06.11.2026: «de aller fleste brukerne alltid ønsker å gå båten i maksimal hastighet fartøyet er kapabel til»,
// also the operations plans): the speed slider's top is full, not a number of knots, and follows the top speed the boat has now (trim,
// the yard's engine, the 90 hp outboard, another vessel), for the next route (S.draftFull, a vessel's own, VKEYS) and the one under way
// (S.plan.full); a route set lower keeps its knots (and follows a trim by trimRescale). A save from before: at or over the top speed is full
function speedPin(){
  if (!(BOAT.vmax > 0)) return;
  if (S.draftFull == null) S.draftFull = !(S.draftSpeed < BOAT.vmax - 0.05);
  if (S.draftFull) S.draftSpeed = BOAT.vmax;
  if (S.plan && S.plan.full == null && S.plan.speed != null) S.plan.full = S.plan.speed >= BOAT.vmax - 0.05;
  if (S.plan && S.plan.full) S.plan.speed = BOAT.vmax;
}
// fishing effort per person: a hand jig (pilk and four fly hooks; there is no rod, and without a jig nobody fishes by hand); an
// electric jigging reel does about twice what a hand jig does, and one person tends up to three reels instead of jigging by hand.
// The hand jig and the reels are twice what they were (the user's test 04.10.2026: 350 kg in nine game hours was a long day for little money)
// The reels one person tends follow the boat's tier of reels (OPP2 of docs/planer/oppgraderinger.md, V1 A, Jonas 07.11.2026: «A»): three
// as bought, four with auto-stop, five with a display and counting (EQUIP.jukseLv tend); a reel fishes as before (machine). jigPer(eq,
// type) asks for a boat; JIG.perPerson is the boat bound now, so the callers outside the core (the dock's fan, the trips) follow it too
const JIG = {hand:2, machine:4.0, get perPerson(){ return jigPer(); }};
function jigPer(eq, type){ return equipTier('jukseLv', eq, type).tend; }
function effortOf(people, jk, hand, per = jigPer()){ return Math.max(0, people - Math.ceil(jk / per)) * hand + jk * JIG.machine; }
function fishEffort(){
  // the people at the rail: those whose chain has them fishing (as if the boat were jigging where it lies)
  // (the minute she is run back up over the ground, one of them is at the helm, not at the rail: alone, nobody jigs; 16b-dyn.js lieDrift,
  // Jonas 17.11.2026)
  const b = S.boat, run = !!(b && b.status === 'fishing' && b.drv && b.drv.up && b.lieHelm != null && S.t - b.lieHelm <= 1);
  const hand = b && b.gear ? JIG.hand : 0, F = workTeam('fiske', 'juksa', 'fishing'), people = Math.max(0, F.n - (run ? 1 : 0)), jk = Math.min(S.equip ? S.equip.jukse : 0, people * jigPer());
  if (S.plan && S.plan.ops && !meAboard()){ const sk = actingSkipper(); return effortOf(people, jk, hand) * (sk ? sk.skill : 0.8) * 0.9; }
  return effortOf(people, jk, hand) * F.eff;
}
// your own share of the effort when you jig by hand at the rail (the jig game takes it over, ui/10-rod-acts.js): 0 when you are not
// aboard, have no hand jig, or tend the reels
function jigMeShare(){
  const b = S.boat; if (!b || !b.gear || !meAboard()) return 0;
  const F = workTeam('fiske', 'juksa', 'fishing'), per = jigPer(), jk = Math.min(S.equip ? S.equip.jukse : 0, F.n * per);
  if (F.n - Math.ceil(jk / per) < 1) return 0;
  const tot = effortOf(F.n, jk, JIG.hand) * F.eff; return tot > 0 ? clamp(JIG.hand * meEff() * fsSkF('juksa') / tot, 0, 1) : 0;
}
// your share if you went to the rail now: «Jukse selv» puts you there (window.jigActive, workAssign), so the button asks this and not
// where you stand this minute (feedback #4 from the test edition, 12.11.2026: a skipper on a break with the crew jigging never saw it)
function jigMeCan(){
  if (typeof window === 'undefined' || window.jigActive) return jigMeShare();
  window.jigActive = true; try { return jigMeShare(); } finally { window.jigActive = false; }
}
const GM = {E:1.05, A:1.0, B:0.85, X:0.6, V:0};

// deterministic noise
function hash(n){ n |= 0; n = Math.imul(n ^ (n >>> 16), 0x45d9f3b); n = Math.imul(n ^ (n >>> 16), 0x45d9f3b); n ^= n >>> 16; return (n >>> 0) / 4294967296; }
function h2(a, b){ return hash((Math.imul(a | 0, 374761393) ^ Math.imul((b | 0) + 1013, 668265263)) + (b | 0)); }
function vn(t, s){ const i = Math.floor(t), f = t - i, u = f * f * (3 - 2 * f); return h2(i, s) * (1 - u) + h2(i + 1, s) * u; }
function sstep(a, b, x){ const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
// the calendar day hour H lies in, counted as gDate rounds it: what goes by the month (seasonal, the climate) is the same all that day
const seasDay = H => Math.floor(Math.floor(EPOCH + H * 3600000) / 86400000);
// (where in the year each day lies is kept: the weather asks some 150 times a game minute for each boat, and a Date each time was a
// twentieth of the time away took to play; D4-1c, 02.01.2027)
const SEAS = new Map();
function seasonal(arr, H){
  const k = seasDay(H); let q = SEAS.get(k);
  if (!q){ const d = gDate(H), mf = d.getUTCMonth() + (d.getUTCDate() - 1) / 31 - 0.5, i0 = Math.floor(mf); q = {i:((i0 % 12) + 12) % 12, f:mf - i0}; if (SEAS.size > 800) SEAS.clear(); SEAS.set(k, q); }
  return arr[q.i] * (1 - q.f) + arr[(q.i + 1) % 12] * q.f;
}

// weather: seasonal climate + low-pressure passages that travel up the coast (V4 of the weather plan; Jonas 09.10.2026: «vi må bygge
// ferdig værsystemene»). The lows come in from the sea in the south-west and go north-east along the coast, each on its own track
// and at its own speed, so a gale reaches Vestlandet first and Finnmark a day later, and one coast can be in a storm while another
// has calm. Where a place lies along the coast and off it (wxPlace) gives its own hour of every low and of the background weather.
// At Senja (WX_REF) the hours are as before; how strong each low is there varies with its track, and on average it is as before.
const WIND_MEAN = [9.2,9.0,8.4,7.0,6.0,5.4,5.0,5.4,6.8,7.8,8.6,9.0];
const STORM_P = [0.12,0.11,0.09,0.06,0.03,0.02,0.02,0.03,0.06,0.09,0.11,0.12];
// tests can hold the weather still: WX_FORCE = {w:11, d:180} (m/s, from degrees)
let WX_FORCE = null;
// the lows' road: a line off the coast from Lindesnes round Stad, past Helgeland, Lofoten and Troms to Nordkapp and Vardø. A place
// is measured along it (s, km from Lindesnes) and across it (c, km, + out to sea on the left of the way the lows go)
const WX_TRACK = [[57.9, 7.0], [59.3, 4.6], [62.2, 4.6], [65.2, 10.6], [67.6, 11.6], [69.4, 15.6], [70.6, 21.8], [71.3, 25.8], [70.6, 31.5]];
const WX_SYN = 45;   // km/h: how fast the background weather moves up the coast
let WXT = null;
function wxTrack(){
  if (WXT) return WXT;
  const pts = WX_TRACK.map(([a, b]) => P(a, b)), seg = []; let s0 = 0;
  for (let i = 0; i + 1 < pts.length; i++){ const a = pts[i], dx = pts[i + 1].x - a.x, dy = pts[i + 1].y - a.y, len = Math.hypot(dx, dy); seg.push({a, dx, dy, len, s0}); s0 += len; }
  WXT = {seg, tot:s0, ref:null};
  WXT.ref = wxMeasure(P(69.4, 17.5));
  // each low's strength at a place is its own (5-14 m/s) times how near its track and its deepest point are; scaled so the lows at
  // Senja are as strong as before on average
  let m = 0, n = 0; for (let k = 0; k < 4000; k++){ m += wxLowShape(k, WXT.ref); n++; } WXT.norm = n / m;
  return WXT;
}
function wxMeasure(p){
  const T = WXT; let best = null;
  for (const g of T.seg){ const t = clamp(((p.x - g.a.x) * g.dx + (p.y - g.a.y) * g.dy) / (g.len * g.len), 0, 1), qx = g.a.x + g.dx * t, qy = g.a.y + g.dy * t, d = Math.hypot(p.x - qx, p.y - qy);
    if (!best || d < best.d){ const z = g.dx * (p.y - g.a.y) - g.dy * (p.x - g.a.x); best = {d, s:g.s0 + t * g.len, c:z > 0 ? -d : d}; } }
  return {s:best.s, c:best.c};
}
// where p lies for the weather (else the boat you follow; Senja before there is a game), the middle of its 5 km cell for all of it: until
// 31.12.2026 it was the first place asked about in the cell that was measured and kept, so the same boat at the same place and hour had a
// little other weather by who had asked before her, and two runs of the same days gave another catch (F4, docs/planer/fangst-lik.md)
// Every cell asked about is kept with what was last reckoned there (D4-1c, 02.01.2027: it was the last cell only, and several boats and
// their gear ask by turns): st the lows by the day, wa and wd the wind by the hour, wf its strength by the day, and sw, we and wn the sea's
// (03b-sea.js). All of them follow from the cell and the hour alone; with the weather held still (WX_FORCE) none is read or written
const WXPQ = new Map();
function wxPlace(p){
  const T = wxTrack(), q = p || herePos(); if (!q) return wxCell(T.ref.s, T.ref.c, 0, null);
  const cx = Math.round(q.x / 5), cy = Math.round(q.y / 5), k = gridKey(cx, cy), m = WXPQ.get(k); if (m) return m;
  const cq = {x:cx * 5, y:cy * 5}, g = wxMeasure(cq), v = wxCell(g.s, g.c, (g.s - T.ref.s) / WX_SYN, cq);
  if (WXPQ.size > 800) WXPQ.clear(); WXPQ.set(k, v); return v;
}
function wxCell(s, c, dt, q){ return {s, c, dt, q, st:null, stk:NaN, wa:new Map(), wd:new Map(), wf:new Map(), sw:null, swH:NaN, we:0, weH:NaN, wn:0, wnH:NaN}; }
// v kept under k in the cell's table, emptied when it is full (the sea looks 39 hours back from each minute)
function wxKeep(M, k, v, n){ if (M.size > n) M.clear(); M.set(k, v); return v; }
// how much of low k reaches a place: more near its track (o, km out to sea, from 120 km inland to 400 km out) and near where along the
// coast it is deepest (a), and the side of the track the place is on
function wxLowShape(k, m){
  const T = WXT, o = -120 + h2(k, 106) * 520, a = (h2(k, 107) * 1.3 - 0.15) * T.tot;
  return (0.45 + 0.55 * Math.exp(-(((m.c - o) / 420) ** 2))) * (0.55 + 0.45 * Math.exp(-(((m.s - a) / 1400) ** 2)));
}
// the lows that pass a place near H: the hour they are deepest there (c), how strong (amp, m/s) and how long (w, hours), and whether
// the place is on the right of the track (the wind veers as it passes) or the left (it backs)
function stormsNear(H, p){
  const T = wxTrack(), q = wxPlace(p), k0 = Math.floor((H - q.dt) / 24);
  if (q.stk === k0) return q.st;   // the lows near a place depend only on the day and the place
  const out = [];
  for (let k = k0 - 3; k <= k0 + 3; k++){
    if (!(h2(k, 101) < STORM_P[gDate(k * 24).getUTCMonth()])) continue;
    const v = 38 + h2(k, 105) * 30, o = -120 + h2(k, 106) * 520;
    out.push({c:k * 24 + h2(k, 102) * 24 + (q.s - T.ref.s) / v, amp:(5 + h2(k, 103) * 9) * wxLowShape(k, q) * T.norm, w:5 + h2(k, 104) * 7, right:q.c < o ? 1 : -1, side:clamp((o - q.c) / 150, -1, 1)});
  }
  q.stk = k0; q.st = out; return out;
}
// the windier and calmer stretches of the coast (the month's strongest wind in climate.json against Senja's, softened), Senja 1
function wxWindF(H, p){ return CLIM ? clamp(Math.pow(climRatio('wmax', H, p), 0.2), 0.92, 1.12) : 1; }
function windAt(H, p){
  if (WX_FORCE) return WX_FORCE.w;
  const q = wxPlace(p), was = q.wa.get(H); if (was !== undefined) return was;
  const Hl = H - q.dt, base = seasonal(WIND_MEAN, Hl), day = seasDay(H); let wf = q.wf.get(day); if (wf === undefined) wf = wxKeep(q.wf, day, wxWindF(H, q.q), 20);
  const n = 0.55 * vn(Hl / 30, 11) + 0.30 * vn(Hl / 9, 23) + 0.15 * vn(Hl / 3, 37);
  let storm = 0; for (const s of stormsNear(H, p)) storm += s.amp * Math.exp(-(((H - s.c) / s.w) ** 2));
  return wxKeep(q.wa, H, Math.max(0.3, (base * (0.1 + 1.8 * n) + storm) * wf), 60);
}
// A low passing north-east along the coast: the wind backs to south ahead of it; on the right of its track it veers through
// south-west to north-west behind the cold front, on the left it backs through east to north (Buys Ballot's law). The turn follows
// the low's share of the wind
function windDir(H, p){
  if (WX_FORCE) return WX_FORCE.d;
  const q = wxPlace(p), was = q.wd.get(H); if (was !== undefined) return was;
  const Hl = H - q.dt, base = ((225 + 400 * (vn(Hl / 40, 55) - 0.5)) % 360 + 360) % 360;
  let sx = 0, sy = 0, sa = 0;
  for (const s of stormsNear(H, p)){ const u = (H - s.c) / s.w, a = s.amp * Math.exp(-u * u), r = 0.5 + 0.5 * s.side, t = Math.tanh(1.3 * u);
    const dR = (235 + 65 * t) * Math.PI / 180, dL = (85 - 65 * t) * Math.PI / 180;
    sx += a * (r * Math.sin(dR) + (1 - r) * Math.sin(dL)); sy += a * (r * Math.cos(dR) + (1 - r) * Math.cos(dL)); sa += a; }
  if (sa < 0.05) return wxKeep(q.wd, H, base, 60);
  const f = clamp(sa / windAt(H, p), 0, 1), b = base * Math.PI / 180, x = (1 - f) * Math.sin(b) + f * sx / sa, y = (1 - f) * Math.cos(b) + f * sy / sa;
  return wxKeep(q.wd, H, ((Math.atan2(x, y) * 180 / Math.PI) % 360 + 360) % 360, 60);
}
function exposure(p){ return 0.2 + 0.8 * expoFar(p) / 255; }
// the waves (hsAt, hsOpen) are in 03b-sea.js
function fcErr(H, now, seed){ const ahead = Math.max(0, H - now), issue = Math.floor(now / 6); return (vn(H / 10, seed + issue) - 0.5) * 0.7 * Math.min(1, ahead / 48); }
function fcWind(H, now, p){ return windAt(H, p) * (1 + fcErr(H - wxPlace(p).dt, now - wxPlace(p).dt, 900)); }
const BF = [0.3,1.6,3.4,5.5,8.0,10.8,13.9,17.2,20.8,24.5,28.5,32.7];
function beaufort(W){ let b = 0; while (b < 12 && W >= BF[b]) b++; return b; }
const AIRT = [-2.5,-2.5,-1.5,1.5,5.5,9,12,11.5,8,3.5,0.5,-1.5];
// V1 of the weather plan (06.10.2026; Jonas: «Vi skal jo ikke ha ekte live-vær, men vi må kunne simulere været langs hele kysten på
// en god måte, med variasjoner fra sted til sted»). The climate at 19 points along the coast (src/data/climate.json from
// tools/climate/fetch.py: monthly means from ERA5 2006-2020 and Open-Meteo's marine API 2023-2025). The simulated weather keeps its own
// ups and downs and is moved by how the place differs from Senja, where the game was calibrated, so Senja itself is as before:
// the air by the difference in temperature, the sea by the difference in sea temperature, the rain and snow by the ratio of the
// precipitation, the cloud by the difference in cover. Between the points, the three nearest by distance (1/d²); p is where it is
// asked for, else the boat you follow.
const CLIMQ = new Map();   // (every cell asked about, and with each its series' values the last day asked about: v, by the series)
let CLIM = null; onCoast(K => { CLIM = (() => { const D = K.climate && K.climate.pts; if (!D || !D.length) return null;
  const pts = D.filter(q => q.t && q.p).map(q => ({...q, at:P(q.lat, q.lon), sst:q.sst || null})), ref = pts.find(q => q.n === 'Senja') || pts[0];
  return {pts, ref}; })(); CLIMQ.clear(); WXPQ.clear(); });
// the weights of the nearest points for p, those of the middle of its 5 km cell (not of who asked first in it, wxPlace)
function climW(p){ if (!CLIM) return null; const q = p || herePos(); if (!q) return [[CLIM.ref, 1]];
  const k = gridKey(Math.round(q.x / 5), Math.round(q.y / 5)), m = CLIMQ.get(k); if (m) return m;
  const cx = Math.round(q.x / 5) * 5, cy = Math.round(q.y / 5) * 5, near = CLIM.pts.map(c => [c, Math.hypot(c.at.x - cx, c.at.y - cy)]).sort((a, b) => a[1] - b[1]).slice(0, 3);
  // (a measuring point in the cell is the whole cell's: Senja, which the game was calibrated on, is exactly itself, tests/climtest.py)
  const own = near.find(([c]) => Math.round(c.at.x / 5) * 5 === cx && Math.round(c.at.y / 5) * 5 === cy); let w = own ? [[own[0], 1]] : near.map(([c, d]) => [c, 1 / (d * d)]); const s = w.reduce((a, x) => a + x[1], 0); w = w.map(([c, x]) => [c, x / s]);
  w.v = new Map(); if (CLIMQ.size > 800) CLIMQ.clear(); CLIMQ.set(k, w); return w; }
// a monthly series (key) at p and H, between the months as seasonal() does, and its difference from Senja
function climV(key, H, p){ const w = climW(p); if (!w) return null; const day = seasDay(H), m = w.v && w.v.get(key); if (m && m.day === day) return m.v;
  let v = 0, s = 0; for (const [c, x] of w){ const a = c[key]; if (!a || a.some(x => x == null)) continue; v += seasonal(a, H) * x; s += x; } const r = s ? v / s : null; if (w.v) w.v.set(key, {day, v:r}); return r; }
function climDiff(key, H, p){ if (!CLIM) return 0; const v = climV(key, H, p), r = CLIM.ref[key] ? seasonal(CLIM.ref[key], H) : null; return v == null || r == null ? 0 : v - r; }
function climRatio(key, H, p){ if (!CLIM) return 1; const v = climV(key, H, p), r = CLIM.ref[key] ? seasonal(CLIM.ref[key], H) : null; return v == null || !r ? 1 : clamp(v / r, 0.3, 3); }
function airTemp(H, p){ const d = gDate(H), hr = d.getUTCHours() + d.getUTCMinutes() / 60; return seasonal(AIRT, H) + climDiff('t', H, p) + (vn(H / 20, 81) - 0.5) * 6 + 1.5 * Math.sin((hr - 9) / 24 * 2 * Math.PI) - Math.max(0, windAt(H, p) - 10) * 0.15; }
// more precipitation a month makes the wet spells come oftener: the threshold of the noise moves with the ratio
function precipAt(H, p){ const r = climRatio('p', H, p); return clamp((vn(H / 8, 71) - 0.56 + 0.18 * Math.log(r)) * 2.6 + (windAt(H, p) - 10) / 14, 0, 1); }
function cloudAt(H, p){ return clamp(0.3 + precipAt(H, p) * 0.9 + (vn(H / 14, 91) - 0.5) * 1.4 + climDiff('cloud', H, p) / 100, 0, 1); }
function visibility(H, p){ const pr = precipAt(H, p), snow = airTemp(H, p) < 1; return clamp(45 - pr * (snow ? 42 : 28) - cloudAt(H, p) * 8, 1.2, 50); }
// the sea's temperature at the surface where p is (°C): Senja's year moved by the difference in the marine API's monthly means
function seaTemp(H, p){ return seasonal(SST, H) + climDiff('sst', H, p); }
// ---- snow and the seasons on land (V2 and V3 of the weather plan; Jonas 09.10.2026: «vi må bygge ferdig værsystemene og årstidene»).
// Reckoned day by day from the first of August, where the place is (a 20 km cell) and at every 100 m of height up to 1 500 m:
// - the snow (SWE, mm of water): the day's precipitation falls as snow below about 0.5 °C and as sleet up to 1.5 °C (mm from the
//   month's normal at the place, climate.json p, shared out by the game's own rain; 65 % of it stays, the rest blows off and
//   sublimates, set so the coast of Troms has about a metre of snow at the most); it melts with the warmth, 4 mm a degree-day, and
//   faster in rain. The air cools 0.65 °C per 100 m and it falls a little more higher up, so the snow lies longer up the hills
//   and comes back there first. On the ground it lies in patches when it is thin (view3d.js).
// - the birch and the grass: the leaves come out when the warmth since spring (degree-days over 5 °C) reaches about 60, the grass
//   greens with it (and keeps a little green through a mild winter without snow); the leaves turn yellow when the ten-day mean falls
//   under 9 °C after midsummer and are gone two weeks later.
const SNOW_Z = 16, SNOW_DZ = 100;
let SEAS_PI = 0, SEASQ = new Map();
function wxDay(d, p){
  // one day (d: whole days since EPOCH) at p: mean air at the sea and the precipitation in mm
  let T = 0, I = 0; for (const h of [3, 9, 15, 21]){ const H = d * 24 + h; T += airTemp(H, p) / 4; I += precipAt(H, p) / 4; }
  if (!SEAS_PI){ let m = 0; for (let k = 0; k < 730; k++) m += precipAt(k * 12 + 5, null); SEAS_PI = Math.max(0.05, m / 730); }
  const mm = (climV('p', d * 24 + 12, p) || 100) / 30.4 * I / SEAS_PI;
  return {T, mm};
}
function seasonAt(H, p){
  const q = p || herePos() || P(69.4, 17.5), k = Math.round(q.x / 20) + ':' + Math.round(q.y / 20), cell = {x:Math.round(q.x / 20) * 20, y:Math.round(q.y / 20) * 20};
  const day = Math.floor(H / 24), g = gDate(H), y0 = g.getUTCMonth() >= 7 ? g.getUTCFullYear() : g.getUTCFullYear() - 1, d0 = Math.floor((Date.UTC(y0, 7, 1) - EPOCH) / 864e5);
  // a new season starts on the first of August, in summer: birch in leaf, the grass green
  let st = SEASQ.get(k);
  if (!st || st.d0 !== d0 || st.day > day){ st = {d0, day:d0 - 1, swe:new Float32Array(SNOW_Z), gdd:999, t10:[], leaf:1, yel:0, fallD:-1, grass:1}; SEASQ.set(k, st); if (SEASQ.size > 64) SEASQ.delete(SEASQ.keys().next().value); }
  while (st.day < day){
    st.day++; const {T, mm} = wxDay(st.day, cell), mo = gDate(st.day * 24 + 12).getUTCMonth();
    for (let i = 0; i < SNOW_Z; i++){
      const z = i * SNOW_DZ, t = T - 0.0065 * z, P = mm * (1 + 0.0004 * z), fs = clamp((1.5 - t) / 1.0, 0, 1);
      let w = st.swe[i] + P * fs * 0.65; if (t > 0) w -= 4 * t + 0.0125 * P * (1 - fs) * t; st.swe[i] = Math.max(0, w);
    }
    // the growing season at the sea: degree-days from the new year's spring, the ten-day mean for the autumn
    st.t10.push(T); if (st.t10.length > 10) st.t10.shift(); const t10 = st.t10.reduce((a, b) => a + b, 0) / st.t10.length;
    if (mo >= 2 && mo <= 6) st.gdd += Math.max(0, T - 5);
    st.leaf = clamp((st.gdd - 40) / 40, 0, 1) * (st.swe[0] < 5 ? 1 : 0.3);
    if (mo >= 7 && st.t10.length >= 10 && t10 < 9 && st.fallD < 0) st.fallD = st.day;
    st.yel = st.fallD >= 0 ? clamp((st.day - st.fallD) / 10, 0, 1) : 0;
    if (st.fallD >= 0 && st.day - st.fallD > 16) st.leaf = Math.max(0, 1 - (st.day - st.fallD - 16) / 6);
    st.grass = Math.max(clamp((st.gdd - 20) / 80, 0, 1) * (st.fallD >= 0 ? clamp(1 - (st.day - st.fallD) / 30, 0, 1) : 1), clamp((t10 - 2) / 6, 0, 0.35)) * (st.swe[0] < 5 ? 1 : 0);
    // the new year: before spring the summer's leaves are gone (birch bare), the warmth since spring starts over
    if (mo < 2){ st.gdd = 0; st.leaf = 0; st.grass = 0; st.yel = 0; st.fallD = -1; }
  }
  return st;
}
// the snow line at p (m): the height where 20 mm of water lies as snow; under the sea when the shore is white (down to −120 m, so
// the patches on the low ground thin out last), 3000 when there is none
function snowLineAt(H, p){
  const st = seasonAt(H, p), w = st.swe, L = 20;
  if (w[0] >= L) return -Math.min(120, (w[0] - L) * 1.5);
  for (let i = 1; i < SNOW_Z; i++) if (w[i] >= L) return (i - 1 + (L - w[i - 1]) / Math.max(1e-6, w[i] - w[i - 1])) * SNOW_DZ;
  return 3000;
}
// the snow at height z (m) at p, mm of water
function snowAt(H, z, p){ const st = seasonAt(H, p), f = clamp(z / SNOW_DZ, 0, SNOW_Z - 1.001), i = Math.floor(f); return st.swe[i] + (st.swe[i + 1] - st.swe[i]) * (f - i); }
const RAD = Math.PI / 180, OBS = {lat:69.35 * RAD, lw:-17.6 * RAD}, OBL = 23.4397 * RAD;
const jdays = H => (gDate(H).getTime() - 3600000) / 86400000 + 2440587.5 - 2451545;   // days since J2000 (UTC)
// where the sky and the tide are reckoned (phase K10 of the coast plan): the place asked for, else the boat you follow; OBS (Senja)
// before there is a game
const herePos = () => (S && S.boat && S.boat.pos) || null;
let OBSQ = {k:'', o:OBS};
function obsAt(p){ if (!p) return OBS; const k = Math.round(p.x / 5) + ':' + Math.round(p.y / 5); if (OBSQ.k !== k){ const l = LL({x:Math.round(p.x / 5) * 5, y:Math.round(p.y / 5) * 5}); OBSQ = {k, o:{lat:l.lat * RAD, lw:-l.lon * RAD}}; } return OBSQ.o; }
function eqToHor(ra, dec, d, ob){
  const O = ob || OBS, th = RAD * (280.16 + 360.9856235 * d) - O.lw, hA = th - ra;
  const alt = Math.asin(Math.sin(O.lat) * Math.sin(dec) + Math.cos(O.lat) * Math.cos(dec) * Math.cos(hA));
  const az = Math.atan2(Math.sin(hA), Math.cos(hA) * Math.sin(O.lat) - Math.tan(dec) * Math.cos(O.lat)) + Math.PI;   // from north, clockwise
  return {alt, az};
}
function sunEq(d){
  const M = RAD * (357.5291 + 0.98560028 * d), C = RAD * (1.9148 * Math.sin(M) + 0.02 * Math.sin(2 * M) + 0.0003 * Math.sin(3 * M)), L = M + C + RAD * 102.9372 + Math.PI;
  return {ra:Math.atan2(Math.sin(L) * Math.cos(OBL), Math.cos(L)), dec:Math.asin(Math.sin(OBL) * Math.sin(L)), dist:149598000};
}
function moonEq(d){
  const L = RAD * (218.316 + 13.176396 * d), M = RAD * (134.963 + 13.064993 * d), F = RAD * (93.272 + 13.229350 * d);
  const lon = L + RAD * 6.289 * Math.sin(M), lat = RAD * 5.128 * Math.sin(F);
  return {ra:Math.atan2(Math.sin(lon) * Math.cos(OBL) - Math.tan(lat) * Math.sin(OBL), Math.cos(lon)), dec:Math.asin(Math.sin(lat) * Math.cos(OBL) + Math.cos(lat) * Math.sin(OBL) * Math.sin(lon)), dist:385001 - 20905 * Math.cos(M)};
}
function sunAt(H, p){ const d = jdays(H), e = sunEq(d), h = eqToHor(e.ra, e.dec, d, obsAt(p || herePos())); return {el:h.alt / RAD + (h.alt > -0.02 ? 0.57 * Math.exp(-h.alt / RAD / 3) : 0), az:h.az}; }
function moonAt(H, p){
  const d = jdays(H), m = moonEq(d), sn = sunEq(d), h = eqToHor(m.ra, m.dec, d, obsAt(p || herePos()));
  const phi = Math.acos(clamp(Math.sin(sn.dec) * Math.sin(m.dec) + Math.cos(sn.dec) * Math.cos(m.dec) * Math.cos(sn.ra - m.ra), -1, 1));
  const inc = Math.atan2(sn.dist * Math.sin(phi), m.dist - sn.dist * Math.cos(phi));
  const ang = Math.atan2(Math.cos(sn.dec) * Math.sin(sn.ra - m.ra), Math.sin(sn.dec) * Math.cos(m.dec) - Math.cos(sn.dec) * Math.sin(m.dec) * Math.cos(sn.ra - m.ra));
  return {el:h.alt / RAD, az:h.az, illum:(1 + Math.cos(inc)) / 2, waxing:ang < 0};
}
function moonName(mo){ const f = mo.illum; return f < 0.04 ? {no:'Nymåne', en:'New moon'} : f > 0.96 ? {no:'Fullmåne', en:'Full moon'} : f < 0.5 ? (mo.waxing ? {no:'Voksende månesigd', en:'Waxing crescent'} : {no:'Minkende månesigd', en:'Waning crescent'}) : (mo.waxing ? {no:'Voksende måne', en:'Waxing gibbous'} : {no:'Minkende måne', en:'Waning gibbous'}); }
// sunrise and sunset for the day containing H (polar day / polar night when there are none)
function sunTimes(H, p){
  p = p || herePos(); const d0 = Math.floor((H + 6) / 24) * 24 - 6; let up = null, dn = null, prev = sunAt(d0, p).el, maxEl = prev, minEl = prev;
  for (let m = 5; m <= 24 * 60; m += 5){ const e = sunAt(d0 + m / 60, p).el; maxEl = Math.max(maxEl, e); minEl = Math.min(minEl, e); if (prev < -0.83 && e >= -0.83 && up === null) up = d0 + m / 60; if (prev >= -0.83 && e < -0.83 && dn === null) dn = d0 + m / 60; prev = e; }
  return {up, dn, always:minEl > -0.83, never:maxEl < -0.83};
}
// the ensign's hours (flaggforskriften, 1927: hoisted at 08 from March to October and at 09 from November to February, lowered at sunset
// and at 21 at the latest; in Nordland, Troms and Finnmark from 10 to 15 from November to February). The pennant has no hours: it flies
// day and night, the year round (Jonas 07.10.2026)
// Jonas 16.11.2026, before the launch: «Flagg oppe hele døgnet»: the ensign flies day and night on every boat (FLAG.always); false gives
// the hours of flaggforskriften back
const FLAG = {always:true};
function flagUp(H, p){
  if (FLAG.always) return true;
  p = p || herePos(); const m = gDate(H).getUTCMonth(), h = hodOf(H), winter = m >= 10 || m <= 1;
  if (winter && LL(p).lat > 65) return h >= 10 && h < 15;
  return h >= (winter ? 9 : 8) && h < 21 && !(h >= 12 && sunAt(H, p).el < -0.83);
}
// ---------- tide: harmonic prediction per place (phase K10 of the coast plan) ----------
// tools/tide/fetch.py fits the constants to Kartverket's prediction for a year at a sea point of each coast tile (data/tide.json:
// x, y, the mean sea level above chart datum zc, and amplitude (m) and phase (degrees) of M2, S2, N2, K2, K1 and O1). At a place the
// three nearest points are blended by the inverse square of the distance, as complex numbers so the phases blend smoothly; from
// 0.3 m of range in the Skagerrak to 3 m in Nordland. Without the table, Senja's constants of before (TIDE_ZC, TIDE_C) everywhere.
const TIDE_ZC = 1.3, TIDE_N = ['M2', 'S2', 'N2', 'K2', 'K1', 'O1'];
const TIDE_C = [[0.86, 300], [0.31, 345], [0.17, 280], [0.09, 345], [0.08, 180], [0.04, 160]];
let TIDEP = null; onCoast(D => { TIDEP = (() => {
  const T = D.tide; if (!T || !T.points || !T.points.length) return null;
  const c = T.cols, at = n => c.indexOf(n);
  return T.points.map(r => ({x:r[at('x')], y:r[at('y')], zc:r[at('zc')], re:TIDE_N.map(n => r[at(n + 'A')] * Math.cos(r[at(n + 'g')] * RAD)), im:TIDE_N.map(n => r[at(n + 'A')] * Math.sin(r[at(n + 'g')] * RAD))}));
})(); });
// (kept for every whole km asked about, not only the last one: with several boats and their gear each minute asks for many places by
// turns, and each time all the points were sorted anew, a seventh of the time away took to play; D4-1c, 02.01.2027)
const TIDE0 = {zc:TIDE_ZC, C:TIDE_C}, TIDEQ = new Map();
function tidePlace(p){
  if (!TIDEP || !p) return TIDE0;
  const cx = Math.round(p.x), cy = Math.round(p.y), k = gridKey(cx, cy), m = TIDEQ.get(k); if (m) return m;
  const near = TIDEP.map(q => [(q.x - cx) ** 2 + (q.y - cy) ** 2, q]).sort((a, b) => a[0] - b[0]).slice(0, 3);
  let W = 0, zc = 0; const re = TIDE_N.map(() => 0), im = TIDE_N.map(() => 0);
  for (const [d2, q] of near){ const w = 1 / Math.max(d2, 1); W += w; zc += w * q.zc; for (let i = 0; i < TIDE_N.length; i++){ re[i] += w * q.re[i]; im[i] += w * q.im[i]; } }
  const v = {zc:zc / W, C:TIDE_N.map((n, i) => [Math.hypot(re[i], im[i]) / W, Math.atan2(im[i], re[i]) / RAD])};
  if (TIDEQ.size > 2000) TIDEQ.clear(); TIDEQ.set(k, v); return v;
}
// metres above mean sea level at hour H, at p (else the boat you follow)
function tideH(H, p){
  const d = jdays(H), Tc = d / 36525, sL = 218.3165 + 481267.8813 * Tc, hL = 280.4661 + 36000.7698 * Tc, pL = 83.3535 + 4069.0137 * Tc;
  const g = gDate(H), T0 = 15 * (g.getUTCHours() - 1 + g.getUTCMinutes() / 60 + g.getUTCSeconds() / 3600), tau = T0 + hL - sL;
  const V = [2 * tau, 2 * T0, 2 * tau - sL + pL, 2 * (T0 + hL), T0 + hL, T0 + hL - 2 * sL], C = tidePlace(p || herePos()).C;
  let z = 0; for (let i = 0; i < 6; i++) z += C[i][0] * Math.cos((V[i] - C[i][1]) * RAD); return z;
}
const tideZC = p => tidePlace(p || herePos()).zc;   // mean sea level above chart datum at p
const tideCD = (H, p) => tideH(H, p) + tideZC(p);   // water level above chart datum: add to charted depths
function tideEvents(H0, hours, p){
  const out = []; let a = tideH(H0 - 0.1, p), b = tideH(H0, p);
  for (let m = 6; m <= hours * 60; m += 6){ const H = H0 + m / 60, c = tideH(H, p); if ((b - a) * (c - b) <= 0 && b !== a) out.push({t:H - 0.1, h:b, kind:c < b ? 'high' : 'low'}); a = b; b = c; }
  return out;
}
// the aurora: dark enough (the sun 7° under), clear enough, and the activity (a slow noise that now and then rises to a storm). The
// auroral oval lies over Northern Norway on most active nights (about 67-71° N), so further south only the stronger nights reach
// the sky, weaker and low in the north (view3d.js draws the curtains further north the weaker it is); p is where it is seen
function auroraAt(H, p){ const q = p || herePos(); if (sunAt(H, q).el > -7) return 0;
  const act = clamp(vn(H / 5, 111) * 1.6 - 0.3, 0, 1), lat = obsAt(q).lat / RAD, need = clamp((67 - lat) / 7.5, 0, 1) * 0.9;
  return clamp((0.5 - cloudAt(H, q)) / 0.5, 0, 1) * (act > need ? (act - need) / (1 - need) : 0); }
function riskLevel(W, hs){ const r = BOAT.risk; if (hs >= r[1] || W >= r[3]) return 2; if (hs >= r[0] || W >= r[2]) return 1; return 0; }
// the danger where she is (the HUD, the weather's rows for here and the open sea, the rescue card, the calm): the coast's boats have no
// wind limit (17.11.2026, Jonas: «Vinden er ikke så farlig»), so the wind alone makes it at most «krevende», and «farlig» is the sea; the
// ocean fleet keeps the wind. The regional wind read «farlig» in a fjord with 0.1–0.2 m of sea (Discord 08.12.2026)
function riskHere(W, hs){ return BOAT.cls === 'hav' ? riskLevel(W, hs) : Math.max(riskLevel(0, hs), Math.min(1, riskLevel(W, 0))); }

// boat
// ---- weight (the user's list 04.10.2026: «mer last og vekt betyr mindre fart ... viktig at ikke dette blir urealistisk»): what she
// carries against what she is rated with (her own weight, half her fuel, a quarter of her hold and one person aboard). A displacement
// hull's resistance at a speed goes with the weight to the 2/3, so at the same power the speed goes with (D0/D)^(2/9), about ^0.22
// (+50 % weight: −9 %); a planing hull feels it more, ^0.5. The fuel at a speed goes with (D/D0)^(2/3)
const FUEL_KG = d => d ? 0.84 : 0.74;   // kg a litre, diesel and petrol
function boatTons(){ const b = S.boat, V = VESSELS[b.type] || VESSELS.skiff; return V.disp + (holdLoad() - S.hold.reduce((a, x) => a + (x.iced ? 0 : lotIce(x)), 0) + (typeof tankLoad === 'function' ? tankLoad() : 0) + (typeof cargoKg === 'function' ? cargoKg() : 0) + (b.ice || 0) + (b.fuel || 0) * FUEL_KG(V.diesel) + 90 * Math.max(1, handsAboard()) + (typeof hullWaterKg === 'function' ? hullWaterKg(b) : 0)) / 1000; }
function boatTons0(){ const V = VESSELS[S.boat.type] || VESSELS.skiff; return V.disp + (V.holdCap * 0.25 + V.fuelCap * 0.5 * FUEL_KG(V.diesel) + 90) / 1000; }
function loadF(){ return clamp(Math.pow(boatTons0() / Math.max(0.1, boatTons()), BOAT.planing ? 0.5 : 0.22), 0.55, 1.08); }
// ---- fouling: weed and barnacles on the hull (S.boat.foul, 0 to 1) slow her up to 15 % and cost up to 25 % more fuel; it grows in
// the sea about three times as fast in summer (June to September) as in winter (full after about three summer months), slowed to 30 %
// by an antifouling coat (EQUIP.antigro); «Skrogrens» on the slip (the yard's job 'hull') takes it off. The old «Rengjort bunn» (S.clean)
// was a different thing and is gone
function foulHour(H){ const b = S.boat, m = gDate(H).getUTCMonth(), r = (m >= 5 && m <= 8 ? 0.012 : 0.004) / 24 * (S.equip && S.equip.antigro ? 0.3 : 1); b.foul = Math.min(1, (b.foul || 0) + r); }
const foulSpeed = () => 1 - 0.15 * ((S.boat && S.boat.foul) || 0), foulFuel = () => 1 + 0.25 * ((S.boat && S.boat.foul) || 0);
// the litres the engine burns, taken from the tank and counted on the trip's common costs (Økonomi 2, Ø2: tripOf in 04-crew.js);
// litres put in at a price keep the tank's average price per litre (b.fuelKrL), which the trip's fuel is priced at
function fuelUse(b, l){ const u = Math.min(b.fuel, Math.max(0, l)); b.fuel -= u; if (u > 0 && typeof tripOf === 'function') tripOf(b).fuelL += u; return u; }
function fuelAdd(b, l, kr0){ const f0 = Math.max(0, b.fuel || 0), p0 = b.fuelKrL || fuelPrice(); b.fuel = f0 + l; if (l > 0) b.fuelKrL = (p0 * f0 + (kr0 || 0)) / (f0 + l); }
// the boat you follow with another step from the yard laid over her (o: {propLv} or {engLv}): her top and cruising speed, and the litres
// an hour at speed v (knots; her cruising speed now when none is given) in calm water, by the same sum as applyVessel. The yard's cards
// and «Båten og utstyret» show now and the next step with it; the litres at the same speed are what the propeller saves
function boatWith(o, v){
  const b = S.boat, T = canBoost(BOAT) && trimOn(b), X0 = speedSum(b, BOAT, T), X1 = speedSum(Object.assign({}, b, o), BOAT, T), at = v != null ? v : BOAT.vcruise;
  const vmax = BOAT.vmax / (1 + X0.sp) * (1 + X1.sp), vcruise = BOAT.vcruise / (1 + X0.sp) * (1 + X1.sp), fk = BOAT.fuelK / (1 + X0.fuel) * (1 + X1.fuel);
  const now = fuelLph(at, 0), lph = now / (fuelBase(at, BOAT.vmax, BOAT.planing) * BOAT.fuelK) * fuelBase(at, vmax, BOAT.planing) * fk;
  return {vmax, vcruise, lph, at};
}
// the top speed with trim k on the boat you follow, instead of the one on (or none): her own speed times one plus the sum with that trim
// (speedSum). The Trim app's «Toppfart med den» (ui/phone/06-render.js trim) asks this, so what it promises is what the trim gives
function trimVmax(k){
  const b = S.boat, T0 = canBoost(BOAT) && trimOn(b), X0 = speedSum(b, BOAT, T0), X1 = speedSum(b, BOAT, BOOSTS[k] || null);
  return BOAT.vmax / (1 + X0.sp) * (1 + X1.sp);
}
function fuelLph(v, W){ const base = fuelBase(v, BOAT.vmax, BOAT.planing); return base * BOAT.fuelK * (1 + 0.015 * W) * Math.pow(boatTons() / boatTons0(), 2 / 3) * foulFuel() * ((typeof turTowing === 'function' && turTowing()) || (typeof ptowTowing === 'function' && ptowTowing()) ? 1.5 : 1); }
function speedCap(hs, cb = 1){ const v = BOAT.vmax * clamp(1 - (hs - 0.3) * BOAT.sea * cb, 0.2, 1) * loadF() * foulSpeed() * (typeof hullSpeed === 'function' ? hullSpeed() : 1); return (typeof turTowing === 'function' && turTowing()) || (typeof ptowTowing === 'function' && ptowTowing()) ? Math.min(v, TUR_TOWV) : v; }   // with a boat in tow (09g-turer.js)

// fish
function noise2(x, y, s){
  const ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy, ux = fx * fx * (3 - 2 * fx), uy = fy * fy * (3 - 2 * fy);
  const h = (a, c) => hash(Math.imul(a, 374761393) ^ Math.imul(c + s * 7919, 668265263));
  return (h(ix, iy) * (1 - ux) + h(ix + 1, iy) * ux) * (1 - uy) + (h(ix, iy + 1) * (1 - ux) + h(ix + 1, iy + 1) * ux) * uy;
}
// steepness of the sea floor (metres per 100 m): fish gather along bank edges and slopes
function slopeAt(p){ const e = 0.1, a = depthF({x:p.x + e, y:p.y}), b = depthF({x:p.x - e, y:p.y}), c = depthF({x:p.x, y:p.y + e}), d = depthF({x:p.x, y:p.y - e}); return Math.hypot(a - b, c - d) / 2; }
// Good spots nobody talks about: patches of better fishing on a 3.5 km pattern that drift. Two fields overlap at any time, each
// sliding its own way at 0.7–1.7 km a day and fading in and out over 240 hours, so the fish move along instead of jumping every
// five days. The blend is scaled back to the spread of one field, so the mean stays where it was.
const HOT = {T:120, v:0.05, cell:3.5};   // hours, km an hour, km
// each field drifts its own way, steered by the species' migration where it has one (migDir in 03f-fiske.js: the skrei's patches drift
// south-west along the coast in winter and back in spring, B2 01.11.2026), and from a reference time in the middle of its life, so the
// drift never adds up to more than its own life's worth
function hotField(sp, p, H, k){
  const si = ALLSP.indexOf(sp), v = HOT.v * (0.6 + 0.8 * h2(k, 720 + si)), d = migDir(sp, p, k, HOT.T, 0.7, 1), tt = H - k * HOT.T;
  return noise2((p.x - d[0] * v * tt) / HOT.cell, (p.y + d[1] * v * tt) / HOT.cell, 20 + si + 97 * k);
}
// P: on a fishing ground in season the spot is lifted towards the best by the ground's pull, n -> 1 - P (1 - n) (feltLiftP in 03j-felt.js,
// Ø14 F2): the spots' own pattern stays, it only stands stronger on the ground (1: no ground)
function hotspot(sp, p, H, P = 1){
  const f = H / HOT.T, k = Math.floor(f), u = sstep(0, 1, f - k), a = hotField(sp, p, H, k), b = hotField(sp, p, H, k + 1);
  let n = clamp(0.5 + ((a - 0.5) * (1 - u) + (b - 0.5) * u) / Math.hypot(1 - u, u), 0, 1); if (P < 1) n = 1 - P * (1 - n); return 0.3 + 1.5 * n * n;
}
// Schools: a finer pattern (400 m) that swims 0.5–1 km an hour. It averages 1, so it moves the bite about within half an hour without
// changing the catch over a day. Since B2 (01.11.2026) the schools swim where the species is going at that time and place (migDir:
// the skrei south-west to the spawning grounds in January-March, the mackerel north in summer, and so on) and wander where it is not,
// in fields of SCHOOL.T hours that fade into each other, so a school can turn without the pattern jumping. The sonar shows the heading.
const SCHOOL = {cell:0.4, amp:0.3, T:6};
function schField(sp, p, H, k, si, v){
  const d = migDir(sp, p, k, SCHOOL.T, 1, 0), tt = H - k * SCHOOL.T;
  return noise2((p.x - d[0] * v * tt) / SCHOOL.cell, (p.y + d[1] * v * tt) / SCHOOL.cell, 60 + si + 31 * (k & 1023));
}
function school(sp, p, H){
  const si = ALLSP.indexOf(sp), v = 0.5 + 0.5 * h2(si, 741), f = H / SCHOOL.T, k = Math.floor(f), u = sstep(0, 1, f - k);
  const a = schField(sp, p, H, k, si, v), b = schField(sp, p, H, k + 1, si, v);
  const n = clamp(0.5 + ((a - 0.5) * (1 - u) + (b - 0.5) * u) / Math.hypot(1 - u, u), 0, 1);
  return 1 - SCHOOL.amp / 2 + SCHOOL.amp * n;
}
// where a species' schools are heading (radians, map north up), for the sonar
function schoolHeading(sp, p, H){
  if (!p) p = S && S.boat ? S.boat.pos : {x:0, y:0}; if (H == null) H = S ? S.t / 60 : 0;
  const f = H / SCHOOL.T, k = Math.floor(f), u = sstep(0, 1, f - k), a = migDir(sp, p, k, SCHOOL.T, 1, 0), b = migDir(sp, p, k + 1, SCHOOL.T, 1, 0);
  return Math.atan2(a[0] * (1 - u) + b[0] * u, a[1] * (1 - u) + b[1] * u);
}
// The fjord lines for coastal cod along the whole coast (insideFjord) and the other rules are in 03e-rules.js.
// Fiskeridirektoratet's statistical locations: the location's polygon from rules.json (03e-rules.js), or near Senja the nearest
// representative point when there are no rule data
const FIELDS = [['05-25', 6, 45], ['05-29', 14, 8], ['05-30', 44, 8], ['05-31', 72, 4], ['05-40', 58, 36], ['05-41', 42, 68], ['05-42', 12, 80]];
function fieldCode(p){ const c = RU.ok && ruLok(p); if (c) return c; const q = LGI(p); if (!insideFjord(p) && q.x < 16) return q.y < 30 ? '05-29' : '05-25'; let best = FIELDS[0], bd = 1e9; for (const f of FIELDS){ if (!insideFjord(p) && (f[0] === '05-40' || f[0] === '05-41')) continue; const d = Math.hypot(q.x - f[1], q.y - f[2]); if (d < bd){ bd = d; best = f; } } return best[0]; }
// where the spawning cod gathers: exposed banks 40–250 m outside the fjords (Senja's three outer grounds had a term of their own here
// until Ø14 F2, 08.11.2026: the grounds of Fiskeridirektoratet there lift the spots as everywhere else, 03j-felt.js)
function skreiSpot(p, d = depthF(p), E = exposure(p)){
  const v = sstep(0.15, 0.6, E) * sstep(30, 60, d) * (1 - sstep(220, 320, d));
  return clamp(v, 0, 1.2) * (insideFjord(p) ? 0.35 : 1);
}
function gauss(u1, u2){ return Math.sqrt(-2 * Math.log(Math.max(1e-9, u1))) * Math.cos(2 * Math.PI * u2); }
// one fish's round weight (kg): cod mixes resident coastal cod with larger spawning cod in the season
function sampleFish(sp, p, H){
  const s = SPECIES[sp]; let sz = s.size;
  if (sp === 'torsk' && Math.random() < skreiShare(p, H)) sz = s.skreiSize;
  return Math.round(sz[0] * Math.exp(sz[1] * gauss(Math.random(), Math.random())) * 100) / 100;
}
function clsOf(sp, kg){ const c = SPECIES[sp].cls; for (let i = 0; i < c.length; i++) if (kg >= c[i][0]) return i; return c.length - 1; }
// directed fishing for redfish is only allowed with jigs in June–August for boats under 15 m; otherwise only as bycatch
// halibut is closed north of 62° N from 20 December to 20 April (høstingsforskriften § 39); live halibut must be released
function kveiteClosed(H, p){ return !RB.sesong('kveite', p, H); }   // (the coast's own, 01f-land.js; Norway's below)
function kveiteClosedNo(H){ const g = gDate(H), m = g.getUTCMonth(), d = g.getUTCDate(); return (m === 11 && d >= 20) || m < 3 || (m === 3 && d <= 20); }
// fishing for halibut: big pilk and heavy line; halibut takes it far more often, other fish rarely, and it bites best around slack tide.
// pilk: whether the halibut pilk is on; by default when halibut is chosen with the halibut gear aboard (jigTake in 10-gear.js asks for either)
function targetF(sp, H, pilk){
  if (!(pilk == null ? S.target === 'kveite' && S.boat.kgear : pilk) || kveiteClosed(H)) return 1;
  if (sp !== 'kveite') return 0.2;
  const cur = Math.abs(tideH(H + 0.5) - tideH(H - 0.5)); return 9 * (1.4 - 0.8 * clamp(cur / 0.35, 0, 1));
}
function uerOpen(H, p){ return RB.sesong('uer', p, H); }   // (the coast's own, 01f-land.js; Norway's below)
function uerOpenNo(H){ const m = gDate(H).getUTCMonth(); return m >= 5 && m <= 7; }
// How much fish of a species there is at a point and hour: 30 × density × effort is kg an hour (one person with a hand jig is effort 2).
// It is split in three so the echo-sounder heat map can share the work between species: what the place gives (denPlace, once
// per point), what the hour gives (denTime, once per hour), and the species' own sum (denSp). density() gives the same numbers.
function denPlace(p){
  if (isLand(p)) return null;
  const d = depthF(p), E = exposure(p);
  // c: the 2 km cell's location (03f-fiske.js); fl: the fishing grounds whose shape reaches the point (03j-felt.js, Ø14 F2);
  // h: the harbour basin (inBasin, below) holds a tenth of the fish (Ø8b S3)
  return {p, d, E, edge:sstep(1.5, 12, slopeAt(p)), skr:-1, c:lokOfCell(p), fl:feltAt(p), h:inBasin(p) ? HARBF : 1};
}
// Little fish stands inside a harbour (Ø8b S3, docs/planer/spillbarhet-fangst.md V5 B, 09.11.2026): measured in ten basins along the
// coast (tests/havnmaal.py), the basin gave 15-160 % of the nearest fishing ground's fish (median 51 %) and over 20 % in 17 of 19
// harbour-months, and in a gale the sheltered basin gave more than the ground (wpen 0.79 against 0.15). A basin is dredged, busy with
// boats and propellers, and the fish stand outside on the grounds, so it holds a tenth of what the place would give; every reader of
// density (the catch, the sounder, the heat map, the gear) sees the same. Not a ban: no rule forbids fishing in a basin in general.
const HARBF = 0.1;
// The basin: within 600 m of a harbour point, the disk of inHarbour (01-world.js) without its 350 m round the way in. That part is set
// only when a route to the harbour is first worked out (approachPath, 07-harbours.js), so the fish at a point would hang on which routes
// this session has made; the basin is the same for everyone from the start. Its own 1 km cells, built again only if PORTS grows.
const BASIN = {m:null, n:-1};
function inBasin(p){
  if (BASIN.n !== PORTS.length){ const m = BASIN.m = new Map(); BASIN.n = PORTS.length;
    for (const pt of PORTS){ if (!pt.p) continue; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++){ const k = (Math.floor(pt.p.x) + a) * 65536 + Math.floor(pt.p.y) + b; let L = m.get(k); if (!L) m.set(k, L = []); L.push(pt.p); } } }
  const L = BASIN.m.get(Math.floor(p.x) * 65536 + Math.floor(p.y)); if (!L) return false;
  for (const q of L) if ((p.x - q.x) * (p.x - q.x) + (p.y - q.y) * (p.y - q.y) < 0.36) return true; return false;
}
// the first time a boat fishes inside a harbour basin (with the jig or her gear), one line in its deck log, once per boat. achMinute
// (09f-merker.js) asks every minute, as fish() is in 05-vessels.js; the fleet is a few boats, and a boat told is passed at once
function harbourNote(){
  for (const v of S.fleet || []){ const b = vget(v, 'boat'); if (!b || b.harbN || b.status !== 'fishing' || !b.pos || !inBasin(b.pos)) continue;
    b.harbN = 1; onVessel(v, () => log('Inne i havna står det lite fisk.', 'Little fish stands inside the harbour.')); }
}
const DENT = {H:NaN, T:null};
function denTime(H){
  if (DENT.H === H) return DENT.T;
  // fk: the month weights for the field from the landing notes, skf: the skrei front per day of shift (03f-fiske.js)
  const T = {uerOpen:uerOpen(H), H, fk:fkMonth(H), skf:{}};
  // cod, haddock and saithe follow their spawning stock from year to year (stockF in 03d-quota.js; 1 in March 2027)
  for (const sp of ALLSP){ const s = SPECIES[sp], f = stockF(sp, H); T[sp] = {av:seasonal(s.av, H) * f, sf:f}; }
  DENT.H = H; DENT.T = T; return T;
}
// How much of a species a place has at this time of year, before the spot, the depth, the schools and the stock in it. The sea
// (denSp) and the Fiskeguide (ui/06f-fishguide.js) ask the same, so the guide cannot promise a month the sea does not have (#358)
function denAv(sp, q, H, T){
  // the season and the place from the landing notes and the migrations (areaF, 03f-fiske.js), where the one table av and the skrei
  // pulse were the same from Lindesnes to Vardø until B2 (01.11.2026); the Greenland halibut and the king crab keep their own areas
  let av = FK_SP[sp] ? fkAvail(sp, q, T) : sp === 'taskekrabbe' ? T[sp].av * taskeAv(q.c, H, T.fk) : sp === 'sjokreps' ? T[sp].av * krepsAv(q.c, H, T.fk) : sp === 'hummer' ? T[sp].av * hummerAv(q.c, H, T.fk) : sp === 'breiflabb' ? T[sp].av * breiflabbAv(q.c, H, T.fk) : sp === 'leppefisk' ? T[sp].av * lepAv(q.c, H, T.fk) : T[sp].av;   // (the brown crab, the Norway lobster, the lobster and the anglerfish by main area from the notes, MK2, S6, S4, steg 192)
  if (sp === 'uer' && !T.uerOpen) av *= 0.15;
  return av;
}
function denSp(sp, q, H, T){
  const s = SPECIES[sp], p = q.p;
  // the fishing grounds in their season lift the good spots (03j-felt.js, Ø14 F2), and the location's mean lift is divided out, so the
  // location has the fish it had and only where in it they stand moves (Senja's six grounds had a circle of their own here until then)
  let v = s.base * (s.prod + (1 - s.prod) * q.E) * (0.6 + 0.4 * q.edge) * hotspot(sp, p, H, feltLiftP(sp, q, H, T)) / feltWl(q.c, sp, T) * 0.95;
  const day = 0.75 + 0.5 * vn(H / 24 + p.x * 0.05, 300 + ALLSP.indexOf(sp));
  const av = denAv(sp, q, H, T);
  if (sp === 'krabbe') v *= kingArea(p); else if (!s.shell) v *= school(sp, p, H);   // (the brown crab's place is the notes', taskeAv, MK2)
  if (s.area) v *= AREAS[s.area](p, q.d, H, q.E);
  return 1.6 * s.k * v * day * av * depthFactor(sp, q.d, tempDepthK(sp, q.c, H)) * stockAt(p, sp, H) * (q.h || 1) + tutBonus(sp, p);   // k: calibration to 2025 catches per boat in Lofoten–Tromsø
}
function density(sp, p, H){ const q = denPlace(p); return q ? denSp(sp, q, H, denTime(H)) : 0; }
// Where the Greenland halibut is (07.10.2026, docs/plan-blakveite.md 1-2): the shelf edge between 300 and 1100 m (none shallower, none
// deeper, which depthFactor alone cannot do, as it never drops below 0.3), from the landing notes of 2025 by area: next to none south of
// 62° N, a little from Storegga to Helgeland and Træna, stray fish in Vestfjorden, the main grounds from Lofoten by Vesterålen, Andøya
// (Bleiksdjupet), Malangsdjupet and Fugløybanken to Tromsøflaket, and less along Finnmark (most in the east: Leira by Berlevåg, the
// Tana fjord, Vardø). In the deep fjord basins of Troms (Malangen, Ullsfjorden, Lyngen) a small, steady stock, which is poorly
// documented. In winter the spawning fish gather on the edge from 70 to 75° N, so the south thins and the north fills.
// The landing notes' Vest-Finnmark (main area 04) starts north of a staircase, not one latitude (#611): Fiskeridirektoratet's layer
// hovedomraader_fom_2018 (gis.fiskeridir.no, MapServer/133), point by point 13.12.2026. Tromsøflaket north of 70.5° N is 04; Øst-Finnmark
// (03) starts at about 25.9° E. In the Troms fjords at 19.5–19.9° E the line runs on the diagonal; the fjord basins are × 0.12 either way.
function eggaArea(p, d, H, E){
  const win = sstep(280, 400, d) * (1 - sstep(1000, 1150, d)); if (win <= 0) return 0;
  const ll = natLL(p), lat = ll.lat, lon = ll.lon; if (lat < 62) return 0;
  let a = 0.15 + 0.85 * sstep(67.6, 68.8, lat);
  if (lat > (lon < 16 ? 71 : lon < 18 ? 70.5 : lon < 19.5 ? 70 : 69.25)) a *= lon > 25.9 ? 0.6 : 0.4;
  if (lat > 67.4 && lat < 68.4 && lon > 13.6 && lon < 16.5) a *= 0.15;      // Vestfjorden, inside the Lofoten wall
  if (E < 0.4 && lat > 68.8) a *= 0.12;                                     // the sheltered fjord basins
  const w = seasonal([1, 0.8, 0.4, 0.1, 0, 0, 0, 0, 0.1, 0.4, 0.8, 1], H);
  a *= lat < 70 ? 1 - 0.45 * w : 1 + 0.3 * w;
  return a * win;
}
// the Norway lobster (S6): none shallower than about 20 m (HI: «Arten lever på 20–800 meters dyp»); half at 20 m, all from 25 m
// the lobster (S4): hard bottom 5-40 m (HI); none deeper than about 60 m, half at 50 m
// the wrasse (S5): the kelp and the rocky shore, none deeper than about 40 m, half at 32 m (HI's reports: the corkwing at 0-10 m, the
// goldsinny and the ballan down to about 30 m)
const AREAS = {egga:eggaArea, kreps:(p, d) => sstep(15, 25, d), hum:(p, d) => 1 - sstep(40, 60, d), lep:(p, d) => 1 - sstep(25, 40, d)};
// The first trip's guaranteed catch is a real patch of skrei on the guide's ground while the guarantee lasts, so the heat map and
// the echo sounder show what the boat gets. It comes on top of the stock and is not fished down; the species mix is the mix the
// guarantee tops up with. Full strength within half the ring's radius, a tenth at its edge.
const TUT_FIELD = 4;   // Gisundet nord
// the first trip's patch: where a start along the coast put it (S.tut.f, ui/08c-start.js), else Gisundet nord
const tutFieldAt = () => (typeof S !== 'undefined' && S && S.tut && S.tut.f) ? S.tut.f : GROUNDS[TUT_FIELD];
// the mix: the patch's own (S.tut.f.mix, the jig's fish that stand there now and are lawful there, ui/08c-start.js tutFieldNear), else
// the skrei mix of the Senja start
const TUTB = {peak:5.2, mix:{torsk:0.72, sei:0.18, hyse:0.1}};
// the first trip's fishing: one hour (ten real minutes; Onboarding 2, O3, 27.10.2026), and the guarantee tops up to a full load (capHold(): the starting
// boat has no hold but one 500 kg tub on deck, 07f-kar.js) within the fishing time, only while the boat fishes (Ø8b S0, V3 C in docs/planer/spillbarhet-fangst.md, Jonas
// 06.11.2026: «det er jo dumt å ikke fylle båten»; it was half the hold from O3). The player may stop when she likes and lands what is aboard
const TUT_FISH_H = 1, TUT_HOLD = 1;
const tutTarget = () => capHold() * TUT_HOLD;
const tutMixOf = () => (typeof S !== 'undefined' && S && S.tut && S.tut.f && S.tut.f.mix) || TUTB.mix;
function tutBonus(sp, p){
  const m = tutMixOf()[sp]; if (!m || !(S && S.tut && S.tut.catch)) return 0;
  const g = tutFieldAt(), d = dist(p, g.p), x = Math.max(0, d - g.r * 0.5) / (g.r * 0.33);
  return TUTB.peak * m * Math.exp(-x * x);
}
// local stock of fish in 2 x 2 km cells of the national frame (1 = untouched): fishing takes it down, it recovers over weeks. S.stock
// holds only the cells below 1, by gridKey, so it covers the whole coast. The value at a point is read between the four nearest
// cell centres, and a catch is taken from the same four cells by the same weights, so the stock has no hard 2 km edges and what
// the heat map shows is what is taken.
const STK = {c:2, K:2600, soft:0.25, near:0.7};   // (soft, near: the shellfish's, stockAt and stockNear)
const stkGet = (m, k) => { const v = m[k]; return v === undefined ? 1 : v; };
const stkSet = (m, k, v) => { if (v < 1) m[k] = v; else delete m[k]; };
function stockIdx(p){ return gridKey(Math.floor(p.x / STK.c), Math.floor(p.y / STK.c)); }
// the four cells around a point and their weights
function stockW(p){
  const gx = p.x / STK.c - 0.5, gy = p.y / STK.c - 0.5, ix = Math.floor(gx), iy = Math.floor(gy), fx = gx - ix, fy = gy - iy;
  return [[gridKey(ix, iy), (1 - fx) * (1 - fy)], [gridKey(ix + 1, iy), fx * (1 - fy)], [gridKey(ix, iy + 1), (1 - fx) * fy], [gridKey(ix + 1, iy + 1), fx * fy]];
}
// every cell over Senja's map at one value (for the tests)
function stockFill(v){ const m = {}; for (let iy = Math.floor(HOME.y0 / STK.c) - 1; iy <= Math.floor(HOME.y1 / STK.c) + 1; iy++) for (let ix = Math.floor(HOME.x0 / STK.c) - 1; ix <= Math.floor(HOME.x1 / STK.c) + 1; ix++) stkSet(m, gridKey(ix, iy), v); return m; }
// Shellfish have their own layer (S.cstk), made when the first pot is hauled; the wrasse S.lstk. (#1137, 29.12.2026, players on Discord:
// «etter setting av teiner så kommer firkanten») A cell holds 650 kg of them, and the layers were read and fished one cell at a time, so
// 30 pots emptied the cell they stood in within a day and the sounder showed it as a black square with sharp edges. The layers are now
// read and taken between the four cells as the fish are, and what the map and the guides show (density) sinks by STK.soft of it: the
// pots have emptied what is within their reach, not the 4 km² round them. What it does to the catch is stockNear. The saved cells mean
// what they did, so an old save's square is soft at once. Only the snow crab's layer is still one value per cell (cell1 in SPECIES):
// no map shows it, and its calibration rests on it. fiskerimodellen.md 5.3-1137, teineruter.test.mjs
// B3 (02.11.2026): for a fish species the stock is the baseline (the balance with the whole fleet's pressure, baseAt in 03g-trykk.js, the
// same for every player) times the deviation in S.stock (what the players have done); without a species, the deviation alone
function stockAt(p, sp, H){
  // the Greenland halibut's own (and the snow crab's, H3a) and the shellfish's: read between the four cells as S.stock is (#1197, #1137:
  // one cell at a time, the catch came off the one cell and the sounder showed it as a hard-edged 2 km square), the snow crab's one cell
  if (sp && (SPECIES[sp].stk || SPECIES[sp].shell)){ const m = S && S[SPECIES[sp].stk || 'cstk']; if (!m) return 1; if (SPECIES[sp].cell1) return stkGet(m, stockIdx(p)); let v = 0; for (const [k, w] of stockW(p)) v += stkGet(m, k) * w; return SPECIES[sp].shell ? 1 - (1 - v) * STK.soft : v; }
  const b = sp ? baseAt(p, sp, H == null ? (S ? S.t / 60 : 0) : H) : 1;
  if (sp && SPECIES[sp].nostk) return b;   // (the mackerel: no local stock, MK1)
  if (!S || !S.stock) return b; let v = 0; for (const [k, w] of stockW(p)) v += stkGet(S.stock, k) * w; return b * v;
}
// What the pots fish on against what density() shows there (#1137): 1 where nothing is taken, less as what is within reach thins out,
// and at least a tenth of the untouched ground in all. e is what is missing from each of the four cells and w its weight. A take in one
// cell reads as sum(w²) of it, a quarter in a corner between four; divided by it all (near 1), one string would thin out as in the old
// cell wherever it stood, but strings in four cells would count four times in the corner between them, and not divided (near 0) a corner
// would give four times what the middle does. 0.7 is set by the catch, old against new, at the best places along the coast
// (tests/teineuke.py): a first haul brings 1.00-1.17 of what it did, with few pots as with many, and a week 0.97-1.29
function stockNear(p, sp){
  const m = S && S[SPECIES[sp].stk || 'cstk']; if (!m || SPECIES[sp].cell1) return 1; let e = 0, q = 0;
  for (const [k, w] of stockW(p)){ e += (1 - stkGet(m, k)) * w; q += w * w; }
  return Math.max(0.1, 1 - e / q ** STK.near) / (1 - e * STK.soft);
}
// npc: the local fleet's take (stockHour), which every game works out for itself; what the player's own boats take is also kept for
// the other players (the shared world V2).
// The haill's extra fish is not the sea's (step 103, Jonas 12.11.2026, «Bare bestanden»: «Haill-fisken trekkes ikke fra ruta, slik den
// garanterte første fangsten gjør i dag. Kjøperen får det samme som før»): every player's catch that comes here was multiplied by
// luck(sp) where it was taken (fish() in 05-vessels.js, the jig game's bites in ui/10-rod-acts.js, soakHour in 10-gear.js with the
// fish in the crab pots, snoSoak in 10d-snokrabbe.js, all in the same minute or hour as this, so luck reads the same), and the stock, the layers of their own and the cells that go to the others (wq().c) give only
// the catch without it. A new caller whose catch has no luck in it passes npc or divides by nothing; tests/unit/haillbestand.test.mjs
function takeStock(p, kg, sp, npc){
  if (sp && SPECIES[sp].nostk) return;   // (the mackerel: no local stock, MK1)
  if (!npc) kg /= luck(sp);
  // (a species with a layer of its own first: the Greenland halibut, the snow crab with stkK, H3a, and the shellfish)
  // (from the four cells by stockW's weights, as it is read, #1197 and #1137; the snow crab's from its one cell)
  if (sp && (SPECIES[sp].stk || SPECIES[sp].shell)){ const s = SPECIES[sp], n = s.stk || 'cstk', K = STK.K * (s.stkK || (s.shell ? 0.25 : 0.4)); if (!S[n]) S[n] = {};
    for (const [k, w] of s.cell1 ? [[stockIdx(p), 1]] : stockW(p)) if (w > 0) stkSet(S[n], k, Math.max(0.1, stkGet(S[n], k) - kg * w / K)); return; }
  if (!S.stock) return; const q = !npc && WSH.rec ? wq().c : null;
  for (const [k, w] of stockW(p)) if (w > 0){ stkSet(S.stock, k, Math.max(0.12, stkGet(S.stock, k) - kg * w / STK.K)); if (q && (q[k] != null || Object.keys(q).length < 3000)) q[k] = (q[k] || 0) + kg * w; }
}
// ---- the shared world V2 (05.10.2026; ui/10h-world.js, supabase/migrations/20261006000000_world_v2.sql): one sea, one quota and one
// market. WSH holds what came down last of what the other players have done: their open-group cod this year (t, counted with the
// fleet's in 03d-quota.js) and how many boats, and what they delivered to each plant (kg at game hour mH, decaying 3 % an hour as
// S.market does). The fish they took comes down cell by cell and is taken from this game's sea at once (wshTake). S.wq holds what
// goes up: the cells this game's boats took fish from, and its sales. rec is on only with the cloud. ----
const WSH = {rec:false, y:0, open:0, boats:0, mkt:{}, mH:0, reg:null, openBoats:0, grp:{}, stock:null};
function wq(){ return S.wq || (S.wq = {c:{}, l:[]}); }
function wshOpen(y){ return WSH.y === y ? WSH.open : 0; }
function wshSat(pid, sp, H){ const m = WSH.mkt[pid]; return m && m[sp] ? m[sp] * Math.pow(0.97, Math.max(0, H - WSH.mH)) : 0; }
function wshTake(k, kg){ if (S.stock && kg > 0) stkSet(S.stock, k, Math.max(0.12, stkGet(S.stock, k) - kg / STK.K)); }
// a sale for the others: kilos a species, and the cod counted on the open group's quota
// (krSp: the value of each species at the plant, for the leaderboard in kroner, Jonas 16.11.2026; 20261116120000_lansering.sql)
// (coQ: in the closed group, the kilos of the cod that went on the partner's quota in a quota cooperation with a member of the lag,
// FL4b part B; the server writes the owner's half from them, 20261208010000_lag2_coop.sql)
function wshLand(port, H, acc, kgSp, codQ, krSp, coQ){ if (!WSH.rec) return; const Q = wq(); if (Q.l.length >= 200) return;
  const items = Object.entries(kgSp).filter(([, kg]) => kg > 0.01).slice(0, 24).map(([sp, kg]) => ({sp, kg:+kg.toFixed(1), kgq:sp === 'torsk' && acc === 'open' ? +codQ.toFixed(1) : sp === 'torsk' && acc === 'lukket' && coQ > 0 ? +Math.min(coQ, kg).toFixed(1) : 0, kr:Math.max(0, Math.round((krSp && krSp[sp]) || 0))}));
  // the boat's name goes with it for the open group's leaderboard (and the company's in the closed group, whose leaderboard shows it:
  // Jonas 05.10.2026); there is no hiding from the others (07.10.2026)
  const ev = typeof evAt === 'function' ? evAt(H, port, items.map(i => i.sp)) : '';   // the shared event it falls in (09c-seasons.js)
  let reg = ''; try { const q = portById(port); if (q && typeof landsdel === 'function') reg = landsdel(q.p); } catch (e){}   // the part of the coast, for the village contest (bygde_top)
  if (items.length) Q.l.push({gh:+H.toFixed(2), y:yearH(H), port, acc, items, boat:String(S.boatName || '').slice(0, 24), company:acc !== 'lukket' ? '' : String(S.company || '').slice(0, 40), ev, reg}); }
// the players' deviation starts untouched: how hard the grounds are worked by the whole fleet is the baseline (B3, baseAt in 03g-trykk.js),
// which took over from the depletion this used to lay round Senja's four grounds
function initStock(){ return {}; }
// (#611, 13.12.2026: «it does not take a lot for a field to get emptied out») the stock's regrowth and the fish that swim into a fished cell
// from round it, an hour: doubled from 0.004 and 0.01, so a fished ground of 5 x 5 cells at half is back to 0.9 in about 7.7 game days
// (15.4 before) and a lone cell in 2.7 (5.3); a ground fished eight hours a day holds at about 0.69 (0.50). The Greenland halibut's own
// layer grows back at a quarter of the rest, as before, and now also fills from the cells round it along the edge
// (#1137) gs: the shellfish's own regrowth, as it was since the crab got its layer; Ds: what comes in from round it, a quarter of the
// fish's (the game's figure; with the fish's own a week in one place gave the crabs 24-30 % more than before, with this 9-12 %)
const STKR = {g:0.008, D:0.02, gb:0.002, gs:0.0015, Ds:0.005};
// one hour of a stock layer: each cell below 1, and its neighbours, moves towards the neighbours' mean and grows back by g(cell, value)
function stkHourLayer(s, D, g){
  const nx = {}, cells = new Set(), at = (x, y) => stkGet(s, gridKey(x, y));
  for (const k in s){ const K = +k, x = gridKeyX(K), y = gridKeyY(K); cells.add(K); cells.add(gridKey(x - 1, y)); cells.add(gridKey(x + 1, y)); cells.add(gridKey(x, y - 1)); cells.add(gridKey(x, y + 1)); }
  for (const K of cells){
    const x = gridKeyX(K), y = gridKeyY(K), v = stkGet(s, K), nb = (at(x - 1, y) + at(x + 1, y) + at(x, y - 1) + at(x, y + 1)) / 4;
    // regrowth has a smallest step, so a cell comes all the way back to 1 (rounding used to stop it at 0.876)
    stkSet(nx, K, Math.round(Math.min(1, v + (v < 1 ? g(K, v) : 0) + (nb - v) * D) * 1e4) / 1e4);
  }
  return nx;
}
// (#611) whether the place is fished down by the players' boats (yours and the others', S.stock), as a fisherman hears it: how far
// down against the usual (below 0.85 counts), about how many hours until it is back to 0.9 if nobody fishes it (the cells round it
// run forward with the same hours as stockHour), and the nearest named ground within 15 km that is not fished down. Null where it is not
function fishedDown(p, H){
  if (!S.stock || !p) return null; const C = fishedDown.c || (fishedDown.c = {k:'', s:null, v:null}), key = stockIdx(p) + ',' + Math.floor(H);   // (the last answer, per cell, game hour and stock layer, which stockHour makes anew each hour: the guide draws often)
  if (C.k !== key || C.s !== S.stock){ C.k = key; C.s = S.stock; C.v = fishedDownAt(p, H); } return C.v;
}
function fishedDownAt(p, H){
  const dev = stockDev(p); if (dev >= 0.85) return null;
  const c = stockIdx(p), cx = gridKeyX(c), cy = gridKeyY(c); let s = {};
  for (let x = cx - 4; x <= cx + 4; x++) for (let y = cy - 4; y <= cy + 4; y++){ const k = gridKey(x, y), v = stkGet(S.stock, k); if (v < 1) stkSet(s, k, v); }
  const at = () => { let v = 0; for (const [k, w] of stockW(p)) v += stkGet(s, k) * w; return v; };
  let h = 0; for (; h < 24 * 60 && at() < 0.9; h++) s = stkHourLayer(s, STKR.D, (K, v) => Math.max((1 - v) * STKR.g * (1 + 2 * skreiFlow(K, H + h)), 0.0001));
  const here = typeof feltNameAt === 'function' ? feltNameAt(p) : null, near = typeof feltNear === 'function' ? feltNear(p, 15) : [];
  const alt = near.find(g => (!here || g.f !== here.f) && stockDev(g.p) >= 0.9) || null;
  return {dev, hours:h, alt:alt ? {n:alt.n, d:alt.d, p:alt.p} : null};
}
function stockHour(H){
  // while the skrei passes, new fish swim into a fished cell on its way: the regrowth up to three times faster (skreiFlow, 03f-fiske.js)
  S.stock = stkHourLayer(S.stock, STKR.D, (K, v) => Math.max((1 - v) * STKR.g * (1 + 2 * skreiFlow(K, H)), 0.0001));
  // the crabs, the lobsters and the wrasse (S5) grow back more slowly and wander less, but do come in from the cells round (#1137; until
  // then nothing did, and an emptied cell took two months to fill)
  for (const n of ['cstk', 'lstk']) if (S[n]) S[n] = stkHourLayer(S[n], STKR.Ds, (K, v) => Math.max((1 - v) * STKR.gs, 0.0001));
  // the Greenland halibut grows slowly and lives long (M 0.12-0.16): its cells come back slower still
  if (S.bstk) S.bstk = stkHourLayer(S.bstk, STKR.D, (K, v) => Math.max((1 - v) * STKR.gb, 0.0001));
  // the snow crab moves about on the bank and fills a fished cell from round it within a couple of weeks (SNOC.back, 10d-snokrabbe.js; an
  // assumption: HI's tagging finds the crab moving some kilometres, no rate was found)
  if (S.sstk){ const c = {}; for (const k in S.sstk){ const v = S.sstk[k]; stkSet(c, k, Math.round(Math.min(1, v + Math.max((1 - v) * SNOC.back, 0.0001)) * 1e4) / 1e4); } S.sstk = c; }
  // the local fleet's take (18 kg an hour a Senja boat, and the three known grounds) went out in B3 (02.11.2026): the whole fleet's
  // pressure is in the baseline (baseAt, 03g-trykk.js), along the whole coast
}
// preferred depth (m) and spread per species: cod and saithe on the banks, haddock deeper, ling and tusk deep
const DPREF = Object.fromEntries(ALLSP.map(sp => [sp, SPECIES[sp].dep]));
// k: the preferred depth moved by the sea's warmth (tempDepthK in 03f-fiske.js; 1 in water the species likes)
// AR1 (steg 172, 30.11.2026): the floor (what is left of the species far from its depth) is the species' own, and one for each side:
// dep:[depth, spread, floor shallower, floor deeper], 0.3 where none is given (as it was for all). Before, no species fell under 30 % of
// its best at the wrong depth, so ling and tusk stood at 10 m and the cod at 400 m (02-species-gear.js has the sources by each species)
const DFLOOR = 0.3;
function depthFit(sp, d, k = 1){ const q = DPREF[sp]; return Math.exp(-((Math.log(Math.max(d, 2) / (q[0] * k)) / q[1]) ** 2)); }
function depthFloor(sp, d, k = 1){ const q = DPREF[sp], f = Math.max(d, 2) < q[0] * k ? q[2] : q[3]; return f == null ? DFLOOR : f; }
function depthFactor(sp, d, k = 1){ const fl = depthFloor(sp, d, k); return fl + (1 - fl) * depthFit(sp, d, k); }
const SST = [3.6,3.1,3.2,3.9,5.6,8.2,10.8,11.4,9.8,7.8,6.0,4.6];
// where a harbour unit stands (07-harbours.js) its quay is dry and its basin dredged
// the depth below chart datum (m): the tiles' depth where they have it, else the sea floor offshore from the core, else the model
// (openness and the distance to the shore)
function depthF(p){ return siteDredge(p, unitDredge(p, isLand(p) ? 0 : DEPTH && mapSimAt(p) && depthHas(p) ? Math.max(0.8, tileDepth(p, depthWater(p))) : offDepth(p))); }   // (the rorbuer's and the naust's berths: siteDredge, 07-harbours.js)
// whether the four cells depthWater reads at p all lie in blocks some pack has: at a tile's seaward edge the next cell's block can be
// one no pack covers (open sea), and that is the model's water, not an error (Autonav over open sea threw «depth block has no
// pack», 08.10.2026). A block a pack has but is not loaded yet still throws, as it should.
// (asked for every depth read: the one block the four cells mostly share is remembered, so the usual read costs a few sums)
const DHC = {k:null, v:true};
function depthHas(p){
  const L = MAPD.L.depth, n = L.n, ix = Math.floor(clamp(p.x / L.c - 0.5, L.ix0, L.ix0 + L.nx - 1.001)), iy = Math.floor(clamp(p.y / L.c - 0.5, L.iy0, L.iy0 + L.ny - 1.001));
  const bx0 = Math.floor(ix / n), by0 = Math.floor(iy / n), bx1 = Math.floor((ix + 1) / n), by1 = Math.floor((iy + 1) / n);
  if (bx0 === bx1 && by0 === by1){ const k = bx0 * 65536 + by0; if (DHC.k !== k){ DHC.k = k; DHC.v = mapBlockKnown(L, bx0, by0); } return DHC.v; }
  return mapBlockKnown(L, bx0, by0) && mapBlockKnown(L, bx1, by0) && mapBlockKnown(L, bx0, by1) && mapBlockKnown(L, bx1, by1);
}
// the sea floor offshore (tools/map/deep.py, 07.10.2026, for the Greenland halibut on the shelf edge): Terrarium's on 1 km cells over the
// whole frame, 0 on land and where it has none. The coast's tiles end 40-65 km out, and the model beyond them is never deeper than
// about 260 m
function deepAt(p){
  const L = MAPD.L.deep; if (!L || !MAPD.core || !MAPD.core.buf) return 0;
  const gx = p.x / L.c - 0.5, gy = p.y / L.c - 0.5; if (gx < L.ix0 || gy < L.iy0 || gx > L.ix0 + L.nx - 1 || gy > L.iy0 + L.ny - 1) return 0;
  return rbil(L, p);
}
function offDepth(p){ const z = deepAt(p); return z > 5 ? z : depthModel(p); }
// a tile's depth where Kartverket has no data is the model (coast.py fills it in): there, deep enough to be off the banks, the offshore
// layer gives the real floor; Kartverket's own soundings are kept
function tileDepth(p, d){ if (d < 150) return d; const z = deepAt(p); return z > d && Math.abs(d - depthModel(p)) <= 8 ? z : d; }   // the cheap read first: the model only when the sea floor is deeper
// the tiles' depth between the four nearest cells that are water (the layer has 0 on the 25 m mask's land): the fine coast decides
// what is land (01d-coast.js), so next to it the water keeps the depth of its own cells rather than running out to 0 (which grounded
// boats in water the chart shows). Where all four are land, the water cells two round; where there are none, 2 m (a sound the mask closed).
// At the outer edge of the tiles (40-65 km out) the cells past it are in a tile with no sim pack: they count as no water, like land
// (before, Autonav's search out there threw «has no pack»)
const depthCell = (L, ix, iy) => mapPackOf(L, Math.floor(ix / L.n), Math.floor(iy / L.n)) ? rcell(L, ix, iy) : 0;
function depthWater(p){
  const L = MAPD.L.depth, gx = clamp(p.x / L.c - 0.5, L.ix0, L.ix0 + L.nx - 1.001), gy = clamp(p.y / L.c - 0.5, L.iy0, L.iy0 + L.ny - 1.001), ix = Math.floor(gx), iy = Math.floor(gy), fx = gx - ix, fy = gy - iy;
  // the four cells are in one block (and p's tile) but where they straddle a block's edge
  const B = L.n, rd = Math.floor(ix / B) === Math.floor((ix + 1) / B) && Math.floor(iy / B) === Math.floor((iy + 1) / B) ? rcell : depthCell;
  const a = rd(L, ix, iy), b = rd(L, ix + 1, iy), c = rd(L, ix, iy + 1), d = rd(L, ix + 1, iy + 1);
  if (a > 0 && b > 0 && c > 0 && d > 0) return ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy) * L.k;
  const wa = a > 0 ? (1 - fx) * (1 - fy) : 0, wb = b > 0 ? fx * (1 - fy) : 0, wc = c > 0 ? (1 - fx) * fy : 0, wd = d > 0 ? fx * fy : 0, w = wa + wb + wc + wd;
  if (w > 1e-6) return (a * wa + b * wb + c * wc + d * wd) / w * L.k;
  let s = 0, n = 0;
  for (let j = iy - 1; j <= iy + 2; j++) for (let i = ix - 1; i <= ix + 2; i++){ if (!mapIn(L, i, j)) continue; const v = depthCell(L, i, j); if (v > 0){ s += v; n++; } }
  return n ? s / n * L.k : 2;
}
function depthAt(p){ return Math.round(depthF(p)); }
function depthModel(p){ return (2 + (13 + 220 * Math.pow(exposure(p), 1.6) + 25 * vn(p.x / 4 + p.y / 7, 5)) * Math.pow(sstep(0, 1.5, coastDistFar(p)), 0.6)); }
function grade(f){ return f >= 85 ? 'E' : f >= 65 ? 'A' : f >= 40 ? 'B' : f >= 15 ? 'X' : 'V'; }
// ---- How the catch keeps (D3 of the operations plan, Jonas 23.10.2026, svar 15a: calibrated against the sources) ----
// Bled and gutted white fish in ice at 0 °C go through the four phases of Huss et al. (FAO Fisheries Technical Paper 348, 1995): fresh
// 0-2 days, neutral 2-6, stale 6-12, spoiled 12-15; cod and haddock are condemned about 16 days after the catch (FAO), and whole cod
// on ice keep 11-14 days by the sensory panels (Matís). The grades follow the phases: E to 2 days, A to 6, B to 12, X to 16, then V.
// Warmer keeps worse by the relative rate of spoilage (1 + 0.1 T)², T °C (FAO, the square root model; packed cod 14 days at 0 °C and
// 6 at 5 °C): fish not iced lie between the sea's and the air's temperature. In chilled sea water (RSW) the fish keep as in ice; frozen
// aboard (a freezer hold) they keep the grade they had. Unbled fish keep twice as badly (the game's: the quality rules want the fish
// bled, and Råfisklaget's minimum prices are for well bled fish, the price of poorly bled fish may be cut by up to 40 %).
const KEEP = {d:[0, 2, 6, 12, 16, 20], f:[100, 85, 65, 40, 15, 0]};
// freshness as days in ice, and back
function keepDay(f){ const {d, f:F} = KEEP; for (let i = 1; i < F.length; i++) if (f >= F[i]) return d[i - 1] + (F[i - 1] - f) / (F[i - 1] - F[i]) * (d[i] - d[i - 1]); return d[d.length - 1]; }
function keepF(day){ const {d, f:F} = KEEP; for (let i = 1; i < d.length; i++) if (day <= d[i]) return F[i - 1] + (F[i] - F[i - 1]) * (day - d[i - 1]) / (d[i] - d[i - 1]); return 0; }
// days in ice a day of x is worth here: 0 frozen, 1 iced, more on deck in the warmth (rrs: (1 + 0.1 T)² where the boat is)
const keepRRS = (H, p) => { const T = Math.max(0, (seaTemp(H, p) + airTemp(H, p)) / 2); return (1 + 0.1 * T) * (1 + 0.1 * T); };
function keepK(x, rrs){ return x.frozen ? 0 : (x.iced ? 1 : rrs) * (x.bled ? 1 : 2); }
// hours until fresh fish at f with k ice days a day are down to f2
function keepHours(f, f2, k){ return k > 0 ? Math.max(0, keepDay(f2) - keepDay(f)) * 24 / k : Infinity; }
// days with few boats out give slightly higher prices; 2025 showed almost no link between local volume and price, so the effect is small
function supplyFactor(H){
  const H0 = Math.floor(H / 24) * 24 + 1; let good = 0, n = 0;
  for (let k = 3; k <= 39; k += 3){ const Hk = H0 - k, hr = gDate(Hk).getUTCHours(); if (hr < 5 || hr > 20) continue; n++; if (windAt(Hk) < 11) good++; }
  return 1.03 - 0.06 * (n ? good / n : 1);
}
// weekly price movement per species (set each Monday), pulled back towards the seasonal level: dev = 0.7 × last week + noise
const WDC = {};
function weekOfH(H){ return Math.floor((H + 6) / 168); }
function weekDev(sp, H){
  const w = weekOfH(H), key = sp + w; if (WDC[key] != null) return WDC[key];
  const i = ALLSP.indexOf(sp), sg = SPECIES[sp].sig; let dv = 0;
  for (let k = w - 16; k <= w; k++) dv = 0.7 * dv + sg * gauss(h2(k * 13 + i * 7 + 5000, 811), h2(k * 17 + i * 3 + 5000, 812));
  return WDC[key] = clamp(dv, -0.25, 0.25);
}
function marketPrice(sp, H, fz){ const s = SPECIES[sp]; return seasonal(fz && s.pmF ? s.pmF : s.pm, H) * (1 + weekDev(sp, H)); }   // fz: frozen at sea (pmF)
// price per kg round weight for one size class at one buyer; the minimum price (with the hook-caught premium) is the floor
function clsPrice(port, sp, c, H, hook, fz){
  const s = SPECIES[sp], cl = s.cls[c], ref = s.cls[s.ref];
  const sat = ((S && S.market && S.market[port.id] && S.market[port.id][sp]) || 0) + wshSat(port.id, sp, H);   // the other players' too
  const mk = marketPrice(sp, H, fz) * port.pf * folkPf(port.id) * supplyFactor(H) * (cl[1] / ref[1]) * Math.max(0.9, 1 - sat / 40000);
  return Math.round(Math.max(cl[1] * (hook !== false && cl[3] ? cl[3] : 1), mk) * 100) / 100;
}
function price(port, sp, H){ return clsPrice(port, sp, SPECIES[sp].ref, H, true); }
// the average over the ten plants nearest the boat (the whole coast's are too many, and too far to matter)
function avgPrice(sp, H, days){ let s = 0, n = 0; const near = plantsNear(S.boat.pos, 10); for (let d = 0; d < days; d++) for (const {pt:q} of near){ s += price(q, sp, H - d * 24); n++; } return n ? s / n : 0; }
// ---------- quotas north of 62° N: the regulation and the year's figures are in 03d-quota.js ----------
function doyH(H){ const g = gDate(H); return Math.floor((g - Date.UTC(g.getUTCFullYear(), 0, 1)) / 864e5); }
function yearH(H){ return gDate(H).getUTCFullYear(); }
function quotaState(){ const y = yearH(S.t / 60); if (!S.quota || S.quota.y !== y){ if (S.quota){ snoFlexNewYear(S.quota, y); codFlexNewYear(S.quota, y); } S.quota = {y, torsk:0, hyse:0, sei:0, makrell:0, snokrabbe:0, snoTq:0, ffW:-1, ffTot:0, ffCod:0, conf:0, confKr:0, byCod:0}; } if (S.quota.snokrabbe == null) S.quota.snokrabbe = 0; if (S.quota.snoTq == null) S.quota.snoTq = 0; return S.quota; }
// Vessels for sale with a closed-group right (deltakeradgang), by quota length (hjemmelslengde). The quotas are the year's (licQ in
// 03d-quota.js): cod as a fixed vessel quota, haddock and saithe as [maximum, guaranteed] kg for the boat's largest length. The price
// is the boat plus the cod quota at the quota price now (kpkAt in 03d-quota.js, KM5: it lives with the cod price and the quota outlook,
// 0.7–1.4 times KPK). KPK, the 2026 price, is an estimate: Hepsøfjord (10.98 m, two quota sets) sold for 17.5 million in 2025, about
// 270 kr/kg; no source publishes quota prices.
const KPK = 260;
const LIC_OFFERS = [
  {id:'u7', ves:'trebat', no:'Gammel tresnekke med hjemmel under 7 m', en:'Old wooden snekke with a right under 7 m'},
  {id:'h7', ves:'snekke', no:'Plastsnekke med hjemmel 7–7,9 m', en:'Fibreglass snekke with a right of 7–7.9 m'},
  {id:'h8', ves:'plastsjark', no:'Plastsjark 31 fot med hjemmel 8–8,9 m', en:'31 ft fibreglass sjark with a right of 8–8.9 m'},
  {id:'h9', ves:'sjark', no:'Havsjark 35 fot med hjemmel 9–9,9 m', en:'35 ft havsjark with a right of 9–9.9 m'},
  {id:'h10', ves:'hurtigsjark', no:'Hurtigsjark med hjemmel 10–10,9 m', en:'Speed sjark with a right of 10–10.9 m'},
  // the same right with the other two 10.99 m boats (Jonas 17.10.2026: the open and the closed group climb the same steps up to 11 m); k tells the offers apart, id is the right
  {id:'h10', k:'h10b', ves:'breisjark', no:'Sjark 36 fot med hjemmel 10–10,9 m', en:'36 ft sjark with a right of 10–10.9 m'},
  {id:'h10', k:'h10n', ves:'sjarkny', no:'Ny hurtigsjark med hjemmel 10–10,9 m', en:'New speed sjark with a right of 10–10.9 m'},
  {id:'h14', ves:'kyst15', no:'Kystbåt 14,99 m med hjemmel 14–14,9 m', en:'14.99 m coastal vessel with a right of 14–14.9 m'},
  {id:'h20', ves:'kyst21', no:'Eldre kystbåt 21 m med hjemmel 20–20,9 m', en:'Older 21 m coastal vessel with a right of 20–20.9 m'}
];
// a right's value at H (now by default): its quota at the quota price then; what it was bought at stays in l.kpk
function licValue(l, H){ return l ? Math.round(licQ(l, H).torsk * kpkAt(H)) : 0; }
// blad B in the fishermen's register, simplified. Deltakerloven § 6 asks the buyer of a closed-group vessel to have fished commercially
// in at least three of the last five years, and blad B (fishing as the main occupation) is the usual proof. Here: 10 landing days with
// you aboard and 1 G of first-hand value (G from 1 May 2026: 136 549 kr, nav.no/grunnbelopet)
const BLADB = {days:10, kr:136549};
// The sales organisation's deductions on the landing note (Norges Råfisklag, «Forklaring til trekk på fiskers avregning», rafisklaget.no,
// read 04.10.2026): the organisation's own levy on the gross value (fresh fish 0,43 % from 1.7.2026), and on the gross less it
// («trekkgrunnlag 1») the pension levy to Garantikassen for fiskere (0,4 % from 1.1.2023, every fisher), the product levy to NAV
// (1,6 % from 1.1.2026, folketrygdloven § 23-5; it pays the fishers' social security above 7,6 % and the employer's tax on crew wages),
// the fisheries research levy (1,35 %), the resource levy to the state (0,42 %) and the control levy (0,22 %, not yet taken from
// vessels under 15 m). The crew's share is reckoned on what is left (an assumption: the crew agreements reckon it after the common costs)
const TREKK_NO = {lag:0.0043, pens:0.004, prod:0.016, forsk:0.0135, ress:0.0042, ktrl:0.0022, ktrlLen:15};
let TREKK = null;
let MVA = null;
let TAX = null;   // the country's own, in force with the rulebook (rbVelg, 01f-land.js); a levy the country has not is 0
// VAT on the first-hand sale through the sales organisation: 11,11 % (merverdiavgiftsloven § 5-8) of the gross less the public levies
// (the same page), only for a fisher in the VAT register, who settles it with the state himself; the game passes it straight on.
// A business must register when its sales pass 50 000 kr in twelve months (merverdiavgiftsloven § 2-1); a fisher's business is then a
// sole proprietorship (enkeltpersonforetak) in the Central Coordinating Register (Enhetsregisteret), which needs no company to fish.
const MVA_NO = {rate:0.1111, limit:50000};
// ---------- the books (Økonomi 2, Ø1, 27.10.2026, docs/planer/okonomi/02-design.md) ----------
// Every krone in or out goes through book(): a cost is negative, an income positive. The categories of the result feed S.stats.revenue
// and S.stats.costs (which the tax, the plan's day statistics and the stats panel read), the year's sums in S.stats.y[year] (the
// accounts in the bank) and the statement S.ledger (the last LEDGER_N postings). The categories outside the result (loans paid out,
// instalments, vessels bought and sold, the transfers between the bank's accounts) move the money only. The tax is a category of its
// own (S.stats.tax). VAT is not booked: it comes with the settlement and goes straight on to the state.
const ACCT = {
  fisk:{s:'in', no:'Fisk levert', en:'Fish landed'}, tillegg:{s:'in', no:'Tillegg, lever og rogn', en:'Premiums, liver and roe'}, oppdrag:{s:'in', no:'Oppdrag', en:'Missions'},
  rente:{s:'in', no:'Renteinntekter', en:'Interest earned'}, annet:{s:'in', no:'Andre inntekter', en:'Other income'},
  trekk:{s:'out', no:'Trekk til Fiskesalgslaget og staten', en:'Sales organisation and state levies'}, mannskap:{s:'out', no:'Mannskap (lott)', en:'Crew (shares)'},
  kvote:{s:'out', no:'Kvotesamarbeid', en:'Quota cooperation'}, diesel:{s:'out', no:'Drivstoff', en:'Fuel'}, is:{s:'out', no:'Is', en:'Ice'}, agn:{s:'out', no:'Agn og egning', en:'Bait and baiting'},
  redskap:{s:'out', no:'Redskap og utstyr', en:'Gear and equipment'}, verft:{s:'out', no:'Verft og verksted', en:'Yard and workshop'}, havn:{s:'out', no:'Havneavgift', en:'Harbour dues'}, proviant:{s:'out', no:'Proviant', en:'Provisions'},
  forsikring:{s:'out', no:'Forsikring og slep', en:'Insurance and towing'}, renter:{s:'out', no:'Rentekostnader', en:'Interest paid'}, regnskap:{s:'out', no:'Regnskap og gebyrer', en:'Books and fees'},
  land:{s:'out', no:'Naust, rorbu, pub og klær', en:'Boathouse, rorbu, pub and clothes'},
  eldre_inn:{s:'in', no:'Inntekter før regnskapet fikk poster', en:'Income before the accounts had categories'}, eldre_ut:{s:'out', no:'Kostnader før regnskapet fikk poster', en:'Costs before the accounts had categories'},
  skatt:{s:'tax', no:'Skatt', en:'Tax'},
  laan:{s:'bal', no:'Lån utbetalt', en:'Loans paid out'}, avdrag:{s:'bal', no:'Avdrag på lån', en:'Loan instalments'}, baat:{s:'bal', no:'Båter kjøpt og solgt', en:'Vessels bought and sold'},
  spare:{s:'bal', no:'Til og fra sparekonto', en:'To and from savings'}, skattekonto:{s:'bal', no:'Til og fra skattekonto', en:'To and from the tax account'}
};
const LEDGER_N = 250;
// a save from before the books: this tax year's income and costs so far (S.tx counts them from the new year) stand as one line each,
// and the advance tax paid this year as the year's tax. Run the first time the books are touched, also for a save from the cloud.
function bookMigrate(){
  const Y = S.stats.y = {}, T = S.tx; if (!T) return;
  const R = Y[T.y] = {}, inn = Math.round(S.stats.revenue - T.rev0), ut = Math.round(S.stats.costs - T.cost0);
  if (inn) R.eldre_inn = inn; if (ut) R.eldre_ut = -ut; if (T.paid) R.skatt = -Math.round(T.paid);
}
const bookYear = (H = S.t / 60) => { if (!S.stats.y) bookMigrate(); const Y = S.stats.y, y = yearH(H); return Y[y] || (Y[y] = {}); };
// parts {category: kr}; one posting on the statement (a landing is one line, with its levies and shares inside). A posting like the
// last one (same text and category, within two game hours: the pump's litres, the day's harbour due) is added to it.
function bookAll(parts, no, en, vid){
  let sum = 0; const Y = bookYear(), P = {}, costsBefore = S.stats.costs;
  for (const k in parts){ const kr0 = Math.round(parts[k] || 0), B = ACCT[k]; if (!kr0 || !B) continue; P[k] = kr0; sum += kr0; Y[k] = (Y[k] || 0) + kr0;
    if (B.s === 'in') S.stats.revenue += kr0; else if (B.s === 'out') S.stats.costs -= kr0; else if (B.s === 'tax') S.stats.tax = (S.stats.tax || 0) - kr0; }
  const ks = Object.keys(P); if (!ks.length) return 0;
  S.cash += sum;
  const L = S.ledger || (S.ledger = []), last = L[L.length - 1], v = vid != null ? vid : S.cur;
  // The company counter is shared. Attribute the change here while its
  // vessel is known, before ledger entries can merge or expire.
  if (S.stats.costs !== costsBefore) planBookCost(v, costsBefore);
  no = no || ACCT[ks[0]].no; en = en || ACCT[ks[0]].en;
  if (last && ks.length === 1 && last.p && Object.keys(last.p).length === 1 && last.p[ks[0]] != null && last.no === no && last.v === v && S.t - last.t < 120){ last.p[ks[0]] += P[ks[0]]; last.kr += sum; last.t = S.t; last.bal = Math.round(S.cash); }
  else { L.push({t:S.t, kr:sum, no, en, p:P, v, bal:Math.round(S.cash)}); if (L.length > LEDGER_N) L.splice(0, L.length - LEDGER_N); }
  return sum;
}
const book = (k, kr0, no, en, vid) => bookAll({[k]:kr0}, no, en, vid);
// a year's result from its sums: income, costs, the result before tax (the depreciation is not booked: it moves no money)
function bookResult(y){ bookYear(); const Y = S.stats.y[y] || {}; let inc = 0, cost = 0; for (const k in Y){ const B = ACCT[k]; if (!B) continue; if (B.s === 'in') inc += Y[k]; else if (B.s === 'out') cost -= Y[k]; }
  return {inc, cost, res:inc - cost, tax:-(Y.skatt || 0), Y}; }
// ---------- the bank's accounts (Økonomi 2, Ø3, 27.10.2026; Jonas: «Automatisk skatteavsetning, rente på sparekonto, kassakreditt med
// rente») ----------
// S.cash is the current account. The tax account (S.bank.skatt) takes a set-aside after each landing and mission paid: by default what the
// tax on this year's profit so far comes to, less what is paid and set aside (taxOwed), at most half of what came in (Jonas: V3 A); or a
// fixed share the player picks (Skatteetaten advises 40 %). The tax is paid from it first. The savings account (S.bank.spare) earns
// interest, takes a fixed share of each landing if the player wants, and counts as equity when a vessel is bought. The overdraft
// (kassekreditt) lets the current account go below zero to a limit, at a higher rate; below the limit nothing can be bought. The rates are
// estimates (V4 A): savings 3,5 %, the overdraft 10 %, its limit 10 % of the fleet's value and at least 20 000 kr.
// The overdraft comes with sea time (Jonas 16.11.2026, before the launch: «Fjerne kreditt for ENK? (forhindre nye spillere i å kjøpe alt
// med en gang)», and his choice «Kassekreditt etter fartstid»): a sole proprietor gets none until kkFsY years of sea time (09e-fartstid.js;
// the fifth year comes in the first week for one who plays steadily); a company (AS) has it as before. The one place sea time opens
// something.
const BANK = {kkMin:20000, kkF:0.10, kkRate:0.10, kkFsY:5, spRate:0.035, autoMax:0.5, pcts:[0.3, 0.4, 0.5], spPcts:[0, 0.1, 0.2, 0.3], notes:3};   // (notes: the landing notes the bank wants before a boat loan, deal)
function bankS(){ const B = S.bank || (S.bank = {}); if (B.kkOld == null) B.kkOld = S.cash < 0; for (const [k, v] of [['skatt', 0], ['spare', 0], ['auto', true], ['pct', 0.4], ['spPct', 0], ['kkAcc', 0], ['spAcc', 0], ['spYr', 0], ['warnD', -1]]) if (B[k] == null) B[k] = v; return B; }
// (a game from before 16.11.2026 that stood below zero when it was first loaded keeps its overdraft, kkOld: nobody is locked out by the
// change; a new game has kkOld false from newState)
const kkOpen = () => S.form === 'AS' || !!bankS().kkOld || fsOf(fsState().p).y >= BANK.kkFsY;
const kkLimit = () => !kkOpen() ? 0 : Math.max(BANK.kkMin, Math.round((S.fleet || []).reduce((a, v) => a + vesselValue(v), 0) * BANK.kkF / 1000) * 1000);
// what can be spent now: the current account and the overdraft not yet used
const spendable = () => S.cash + kkLimit();
// the equity a purchase can use: the current account above zero and the savings
const eqCash = () => Math.max(0, S.cash) + bankS().spare;
// (taxOwed, what the tax account should hold, is with the tax below)
// a move between the current account and one of the others (k 'skatt' or 'spare'); kr > 0 into the other account. Returns what moved.
function bankMove(k, kr0, no, en){ const B = bankS(); let x = Math.round(kr0); if (x > 0) x = Math.min(x, Math.max(0, S.cash)); else x = -Math.min(-x, B[k]); if (!x) return 0;
  B[k] += x; bookAll({[k === 'skatt' ? 'skattekonto' : 'spare']:-x}, no || (x > 0 ? (k === 'skatt' ? 'Til skattekontoen' : 'Til sparekontoen') : (k === 'skatt' ? 'Fra skattekontoen' : 'Fra sparekontoen')), en || (x > 0 ? 'To the ' + (k === 'skatt' ? 'tax account' : 'savings') : 'From the ' + (k === 'skatt' ? 'tax account' : 'savings'))); return x; }
// after money has come in (a landing, a mission): the set-aside for the tax, and the share to savings
function bankAfterIncome(inKr){
  const B = bankS(); if (!(inKr > 0)) return;
  const tx = B.auto ? Math.min(Math.max(0, taxOwed() - B.skatt), inKr * BANK.autoMax) : inKr * (B.pct || 0);
  if (tx >= 1) bankMove('skatt', tx, 'Avsatt til skatt', 'Set aside for tax');
  else if (B.auto && B.skatt - taxOwed() >= 1) bankMove('skatt', -(B.skatt - taxOwed()), 'Mer avsatt enn skatten, tilbake', 'More set aside than the tax, back');   // the automatic set-aside follows the tax down too
  if (B.spPct > 0) bankMove('spare', inKr * B.spPct, 'Fast sparing', 'Regular savings');
}
// the tax paid: from the tax account first, the rest from the current account; a refund comes to the current account
function taxPay(kr0, no, en){ const B = bankS(), x = Math.round(kr0); if (!x) return; if (x < 0){ book('skatt', -x, no, en); return; }
  const from = Math.min(B.skatt, x); B.skatt -= from; bookAll({skatt:-x, skattekonto:from}, no, en); }
// more on the tax account than the tax still owed goes back to the current account (after the settlement)
function bankRelease(){ const B = bankS(), extra = Math.round(B.skatt - taxOwed()); if (extra >= 1){ bankMove('skatt', -extra, 'Overskudd på skattekontoen tilbake', 'Surplus on the tax account back');
  msg('Kystbanken', kr(extra) + ' mer enn skatten var avsatt på skattekontoen og er flyttet tilbake til brukskontoen.', 'NOK ' + extra + ' more than the tax was set aside on the tax account and has been moved back to the current account.'); } }
// at midnight: the overdraft's interest and the savings' interest run by the day and are paid the first of the month; a current account
// below the overdraft's limit is told once a day
function bankDay(H){
  const B = bankS(), d = gDate(H);
  if (S.cash < 0) B.kkAcc += -S.cash * BANK.kkRate / 365;
  if (B.spare > 0) B.spAcc += B.spare * BANK.spRate / 365;
  if (d.getUTCDate() === 1){
    if (B.kkAcc >= 1){ const k0 = Math.round(B.kkAcc); B.kkAcc = 0; book('renter', -k0, 'Renter på kassekreditten', 'Overdraft interest'); }
    if (B.spAcc >= 1){ const s0 = Math.round(B.spAcc); B.spAcc = 0; B.spare += s0; bookAll({rente:s0, spare:-s0}, 'Renter på sparekontoen', 'Interest on savings'); }
  }
  const day = Math.floor(H / 24); if (S.cash < -kkLimit() && B.warnD !== day){ B.warnD = day;
    if (!kkOpen()) msg('Kystbanken', 'Brukskontoen er ' + kr(-S.cash) + ' i minus, og du har ikke kassekreditt ennå (den kommer med ' + BANK.kkFsY + ' års fartstid). Til kontoen er i pluss igjen, kan du ikke kjøpe noe. Lever fisk, eller flytt penger fra sparekontoen.', 'The current account is NOK ' + (-Math.round(S.cash)) + ' overdrawn, and you have no overdraft yet (it comes with ' + BANK.kkFsY + ' years of sea time). Until the account is above zero again, nothing can be bought. Land some fish, or move money from savings.');
    else msg('Kystbanken', 'Brukskontoen er ' + kr(-S.cash) + ' i minus, over rammen på kassekreditten (' + kr(kkLimit()) + '). Til den er under rammen igjen, kan du ikke kjøpe noe. Lever fisk, eller flytt penger fra sparekontoen.', 'The current account is NOK ' + (-Math.round(S.cash)) + ' overdrawn, over the overdraft limit (NOK ' + kkLimit() + '). Until it is within the limit again, nothing can be bought. Land fish, or move money from the savings.'); }
}
// Income tax (E4 04.10.2026; Økonomi 2, Ø4 27.10.2026: the terms and the settlement as in life, docs/planer/okonomi/02-design.md).
// The year's profit is the income less the costs in the books (the levies, the shares, fuel, gear, interest ...; not the instalments, the
// vessels bought or the tax itself) less the depreciation: 14 % a year of each vessel's tax value (saldogruppe e; S.saldo, set at 70 % of
// the price when bought, a quota right not depreciated; equipment is a cost when bought). A loss is carried forward (skatteloven
// § 14-6), the sole proprietor's and the company's apart.
// ENK: the profit is the owner's income: 22 % on it less the fisherman's deduction (§ 6-60: 30 %, at most 160 000 kr, with 130 days
// fishing) and the personal allowance; social security 7,6 % (the fishers' rate) and the bracket tax on the personal income, which is
// the profit less the shielding (skjermingsfradrag: the business's assets, the vessels' tax values and the quota rights, at the
// shielding rate, an estimate). The advance (forskuddsskatt) falls due in four equal terms 15 March, 15 June, 15 September and
// 15 December of the year itself (skattebetalingsloven § 10-20 (1), from 2021), set at last year's tax and changed when the year looks
// more than 20 % different (as a new estimate sent in); under 2 000 kr it all falls due 15 June. The settlement comes in June the
// year after (20 June here): what is still owed is taken, too much comes back.
// AS: 22 % of the profit, all of which stays in the company (Jonas 27.10.2026: no private economy). Its advance falls due in two terms
// 15 February and 15 April the year after (§ 10-20 (3)), each half the last tax set; the accountant reports a change when the year is
// more than 20 % different. The settlement comes in October the year after (20 October here). The books cost 30 000 kr a year (an
// estimate). Founding the company in the year splits it: the profit until then is the sole proprietor's.
// The rates are 2026's (regjeringen.no «Skattesatser 2026», Sticos, Sands; Lovdata and Skatteetaten shut from here, found by search
// 04.10 and 27.10.2026). Each payment is told by Skatteetaten a week before, and is taken from the tax account first (taxPay).
const TAX_NO = {av:taxOfNo, alm:0.22, pfrad:114540, trygd:0.076, tlow:99650, trinn:[[226100, 0.017], [318300, 0.04], [725050, 0.137], [980100, 0.168], [1467200, 0.178]],
  fisk:{share:0.30, max:160000, days:130}, as:{rate:0.22, capital:30000, fee:5570, books:30000}, dep:0.14, depF:1, skjerm:0.035, min:2000, change:0.2, warnD:7,
  enkT:[[2, 15], [5, 15], [8, 15], [11, 15]], enkSettle:[5, 20], asT:[[1, 15], [3, 15]], asSettle:[9, 20]};
// the tax of a profit P: form 'ENK' or 'AS', days fishing, the shielding deduction (ENK), the loss carried forward
function taxOf(P, form, days, skj = 0, carry = 0){ return TAX.av(P, form, days, skj, carry); }
function taxOfNo(P, form, days, skj = 0, carry = 0){
  const R = {P:Math.round(P), carry:0, fd:0, skj:0, alm:0, tryg:0, trinn:0, sum:0}; R.carry = Math.round(Math.min(Math.max(0, P), carry || 0)); P -= R.carry; if (P <= 0) return R;
  if (form === 'AS'){ R.alm = Math.round(P * TAX.as.rate); R.sum = R.alm; return R; }
  R.fd = days >= TAX.fisk.days ? Math.round(Math.min(P * TAX.fisk.share, TAX.fisk.max)) : 0;
  R.skj = Math.round(Math.min(P, skj)); const PI = P - R.skj;   // the personal income (skj below 0: interest added back, skjOf)
  R.alm = Math.round(Math.max(0, P - R.fd - TAX.pfrad) * TAX.alm); R.tryg = PI > TAX.tlow ? Math.round(Math.min(PI * TAX.trygd, (PI - TAX.tlow) * 0.25)) : 0;
  const B = TAX.trinn; for (let i = 0; i < B.length; i++){ const lo = B[i][0], hi = i + 1 < B.length ? B[i + 1][0] : Infinity; if (PI > lo) R.trinn += (Math.min(PI, hi) - lo) * B[i][1]; }
  R.trinn = Math.round(R.trinn); R.sum = R.alm + R.tryg + R.trinn; return R;
}
// each vessel's tax value (saldo): its price when first seen (the quota right is apart, licValue, and is not depreciated), less 14 % a year
function saldoOf(v){ const T = S.saldo || (S.saldo = {});
  if (S.saldoV !== 2){ for (const k in T) T[k] = Math.round(T[k] / 0.7); S.saldoV = 2; }   // (before 28.10.2026 the tax value was 70 % of the price)
  if (T[v.id] == null) T[v.id] = Math.round(VESSELS[vget(v, 'boat').type].price * TAX.depF); return T[v.id]; }
const depBase = () => (S.fleet || []).reduce((a, v) => a + saldoOf(v), 0);
// the company's worth (01.12.2026, Jonas: «bokført verdi»; the leaderboard's «Selskapsverdi», the profile and the balance in Bank →
// Regnskap): the vessels at their book value (saldoOf: the price less 14 % a year, as the books and the tax), the rights at today's
// valuation (licValue with the structure quotas, the free ones in the company too), the account and the savings, less the loans. Not the
// tax account (it is owed), nor gear and the yard's rebuilds (a cost when bought, as in the books). Before, the fleet counted 70 % of the
// price (vesselValue: the trade-in), so a boat bought on the bank's 80 % put the worth below zero (69 of 447 players, 01.12.2026)
function companyWorth(){
  // (an ocean permit at havValue, what the purchase paid for it in havPrice; licValue reads only its cod, and the snow crab permit has
  // none: the kontroll 01.12.2026 found a snow crab vessel bought on a loan 13 mill. kr below zero. A vessel whose figures cannot be
  // read is left out, not the whole worth: the profile would send 0)
  const F = S.fleet || [], st = l => l && l.extra == null && l.st ? Object.assign({}, l, {extra:l.st.reduce((a, x) => a + (x.kf || 0), 0)}) : l;
  const lw = l => !l ? 0 : (l.hav || HAVLIC[l.id]) && typeof havValue === 'function' ? havValue(l) : licValue(st(l));
  let boats = 0, rights = 0; for (const v of F){ try { const b = saldoOf(v), r = lw(vget(v, 'lic')); boats += b; rights += r; } catch (e){} }
  for (const f of S.licFree || []) try { rights += lw(f); } catch (e){}
  const B = S.bank || {}, debt = (S.loan ? S.loan.bal : 0) + (S.loanIN ? S.loanIN.bal : 0), money = (S.cash || 0) + (B.spare || 0);
  return {boats:Math.round(boats), rights:Math.round(rights), value:Math.round(boats + rights), money:Math.round(money), debt:Math.round(debt), worth:Math.round(boats + rights + money - debt)};
}
// the shielding base: the vessels' tax values and the quota rights
const skjBase = () => depBase() + (S.fleet || []).reduce((a, v) => a + licValue(vget(v, 'lic')), 0);
// the shielding for the sole proprietor (skatteloven §§ 12-11, 12-13): 3,5 % (anslag) of the vessels' tax values and the quota less the
// debt to the bank (the loans and the overdraft). The interest is a cost and lowers the 22 % in full; on the debt above the assets it is
// added back to the personal income, so a large loan gives the interest's deduction once, not a shielding of assets the bank owns as
// well. frac: the part of the year; ri: the interest booked so far scaled to the reckoning (1 = as booked). Before 28.10.2026 the debt was
// not taken off (CapteinAdrian's question), which gave an indebted sole proprietor a little too little trygdeavgift and trinnskatt.
function skjOf(frac, ri = 1){ const g = skjBase(), d = debt() + Math.max(0, -S.cash), Y = S.stats.y && S.tx ? S.stats.y[S.tx.y] || {} : {}, rent = Math.max(0, -(Y.renter || 0)) * ri;
  return Math.max(0, g - d) * TAX.skjerm * frac - (d > g ? rent * (d - g) / d : 0); }
const txForm = () => S.form === 'AS' ? 'AS' : 'ENK';
const taxCarry = () => S.taxCarry || (S.taxCarry = {ENK:0, AS:0});
function txInit(H, adv){ S.tx = {y:gDate(H).getUTCFullYear(), rev0:S.stats.revenue, cost0:S.stats.costs, f0:0, paid:0, adv:adv || 0, days:[], enk:null}; }
// the part of the calendar year that has gone at game hour H
function yearFrac(H){ const d = gDate(H), y = d.getUTCFullYear(), y0 = Date.UTC(y, 0, 1); return clamp((d.getTime() - y0) / (Date.UTC(y + 1, 0, 1) - y0), 0, 1); }
// the profit of the year so far (of the company's part, when it was founded in the year), with the depreciation for the part that has gone
function txProfit(H){ const T = S.tx, d = gDate(H), y0 = Date.UTC(T.y, 0, 1), frac = clamp((d.getTime() - y0) / (Date.UTC(T.y + 1, 0, 1) - y0), 0, 1);
  return (S.stats.revenue - T.rev0) - (S.stats.costs - T.cost0) - depBase() * TAX.dep * Math.max(0, frac - (T.f0 || 0)) + (T.pre || 0); }
// the tax of the sole proprietor's part of this year so far, and of the company's part
function txNow(H = S.t / 60){ const T = S.tx; if (!T) return {enk:null, as:null};
  const P = txProfit(H), C = taxCarry(), skj = skjOf(yearFrac(H));
  if (S.form === 'AS') return {enk:null, as:taxOf(P, 'AS', 0, 0, C.AS)};
  return {enk:taxOf(P, 'ENK', T.days.length, skj, C.ENK), as:null};
}
// the tax still owed: this year's so far less the advance paid, and the years closed but not settled. What the tax account should hold.
function taxOwed(H = S.t / 60){ if (!S.tx) return 0; const N = txNow(H); let o = (N.enk ? N.enk.sum : 0) + (N.as ? N.as.sum : 0) - S.tx.paid;   // (T.paid: the sole proprietor's terms, or a company's advance from before the terms)
  for (const y in (S.txY || {})){ const Y = S.txY[y]; for (const k of ['enk', 'as']) if (Y[k] && !Y[k].settled) o += Y[k].R.sum - Y[k].paid; }
  return Math.max(0, Math.round(o)); }
// the sole proprietor's advance for the year: last year's tax, changed when the year so far, carried to a whole year, is more than 20 %
// off (the first year it is that estimate); the year's part until the company was founded when it was
function enkAdv(H){ const T = S.tx; if (S.form === 'AS') return T.paid;
  const fr = Math.max(0.2, yearFrac(H)), est = taxOf(txProfit(H) / fr, 'ENK', T.days.length / fr, skjOf(1, 1 / fr), taxCarry().ENK).sum;
  return Math.abs(est - T.adv) > TAX.change * Math.max(T.adv, TAX.min) ? est : T.adv; }
const atDay = (d, md) => d.getUTCMonth() === md[0] && d.getUTCDate() === md[1];
const taxDate = (y, md) => Date.UTC(y, md[0], md[1]);
// the payments ahead in the next year: [{t (ms), kind, y, kr}] (the amounts as they look now)
function taxPlan(H = S.t / 60){
  const T = S.tx, d = gDate(H), now = d.getTime(), out = [], y = d.getUTCFullYear(); if (!T) return out;
  if (S.form !== 'AS'){ const adv = enkAdv(H), left = TAX.enkT.filter(md => taxDate(T.y, md) >= now - 864e5 + 1); const small = adv < TAX.min;
    left.forEach((md, i) => { const kr0 = small ? (md[0] === 5 ? Math.max(0, adv - T.paid) : 0) : Math.max(0, (adv - T.paid) / left.length); if (kr0 >= 1) out.push({t:taxDate(T.y, md), kind:'enk', y:T.y, kr:Math.round(kr0)}); }); }
  for (const yy in (S.txY || {})){ const Y = S.txY[yy], n = +yy;
    if (Y.enk && !Y.enk.settled) out.push({t:taxDate(n + 1, TAX.enkSettle), kind:'enkS', y:n, kr:Y.enk.R.sum - Y.enk.paid});
    if (Y.as && !Y.as.settled){ const tk = asBase(n) >= TAX.min ? Math.round(asBase(n) / 2) : 0; let left = Math.max(0, Y.as.R.sum - Y.as.paid), sum = 0;
      TAX.asT.forEach((md, i) => { if (i < (Y.as.terms || 0) || !tk) return; const kr0 = Math.min(tk, left); left -= kr0; sum += kr0; if (kr0 >= 1) out.push({t:taxDate(n + 1, md), kind:'as', y:n, kr:kr0}); });
      out.push({t:taxDate(n + 1, TAX.asSettle), kind:'asS', y:n, kr:Y.as.R.sum - Y.as.paid - sum}); } }
  return out.filter(x => x.t >= now - 864e5 + 1 && Math.abs(x.kr) >= 1).sort((a, b) => a.t - b.t);
}
// the company's advance for a year: the last tax set (the year before's), or the year's own when it is more than 20 % off (the
// accountant reports the change)
function asBase(y){ const Y = (S.txY || {})[y], P = (S.txY || {})[y - 1], own = Y && Y.as ? Y.as.R.sum : 0, last = P && P.as ? P.as.R.sum : 0;
  return Math.abs(own - last) > TAX.change * Math.max(last, TAX.min) ? own : last; }
const TAXK = {enk:['Forskuddsskatt', 'Advance tax'], enkS:['Skatteoppgjøret', 'The tax settlement'], as:['Forskuddsskatt for selskapet', 'The company\'s advance tax'], asS:['Skatteoppgjøret for selskapet', 'The company\'s tax settlement']};
// the year that has ended: its profit and tax set, the loss carried, the vessels' tax values written down, the next year's advance
function txClose(H){
  const T = S.tx, C = taxCarry(), Y = (S.txY || (S.txY = {}))[T.y] = {form:txForm()}, P = txProfit(H), skj = skjOf(1 - (T.f0 || 0));
  const part = (P0, form, days, sk, paid) => { const R = taxOf(P0, form, days, sk, C[form]); C[form] += P0 < 0 ? -P0 : -R.carry; return {P:Math.round(P0), days, R, paid:Math.round(paid || 0), settled:false, terms:0}; };
  // (an AS whole year has paid nothing in the year under the terms; what a save paid in it under the quarterly advance before 27.10.2026
  // counts: T.paid is then the company's, CapteinAdrian 28.10.2026)
  if (S.form === 'AS') Y.as = part(P, 'AS', 0, 0, T.paid); else Y.enk = part(P, 'ENK', T.days.length, skj, T.paid);
  const tax = (Y.enk ? Y.enk.R.sum : 0) + (Y.as ? Y.as.R.sum : 0);
  { bookYear(); const Yp = S.stats.y[T.y] || (S.stats.y[T.y] = {}); Yp._dep = Math.round(depBase() * TAX.dep); Yp._tax = tax; }   // for the accounts (bookResult)
  for (const v of S.fleet || []) S.saldo[v.id] = Math.round(saldoOf(v) * (1 - TAX.dep));
  for (const yy of Object.keys(S.txY)) if (+yy < T.y - 3) delete S.txY[yy];
  const y0 = T.y; txInit(H, S.form === 'AS' ? 0 : (Y.enk ? Y.enk.R.sum : 0));
  msg(ORD.skatt[0], 'Regnskapsåret ' + y0 + ' er avsluttet: overskudd ' + kr((Y.enk ? Y.enk.P : 0) + (Y.as ? Y.as.P : 0)) + ', beregnet skatt ' + kr(tax) + '. ' + (Y.enk ? 'Skatteoppgjøret for enkeltpersonforetaket kommer i juni. ' : '') + (Y.as ? 'Selskapet betaler forskudd 15. februar og 15. april, og oppgjøret kommer i oktober.' : ''),
    'The financial year ' + y0 + ' is closed: profit NOK ' + ((Y.enk ? Y.enk.P : 0) + (Y.as ? Y.as.P : 0)) + ', tax reckoned NOK ' + tax + '. ' + (Y.enk ? 'The sole proprietorship\'s settlement comes in June. ' : '') + (Y.as ? 'The company pays its advance 15 February and 15 April, and the settlement comes in October.' : ''));
}
// a day with you aboard at sea counts as a day fishing (skatteloven § 6-60), whenever in the day; marked every hour (hourly). Before 28.10.2026
// only a boat at sea at midnight counted, so a day's fishing from port to port did not.
function taxDayMark(H){ if (!S.tx) return; taxFix(H); const T = S.tx, mv = vesselById(S.me), mb = mv ? vget(mv, 'boat') : null, day = Math.floor(H / 24);
  if (mb && ['sailing', 'fishing'].includes(mb.status) && T.days[T.days.length - 1] !== day && gDate(H).getUTCFullYear() === T.y) T.days.push(day); }
// the corrections of 28.10.2026 for saves from before (CapteinAdrian): a year split at a company's founding is put together again; the
// days fishing get the landing days of the year the midnight count missed; a company that paid the advance in the income year under the
// quarterly rules (before 27.10.2026) gets interest on it from when it was paid until when a company pays it (15 February and 15 April
// the year after), as rentegodtgjørelse (tax free) at the savings rate
function taxFix(H){
  const T = S.tx; if (!T || S.txFix >= 2) return; S.txFix = 2;
  if (T.enk){ T.pre = (T.pre || 0) + T.enk.P; T.enk = null; }
  { const have = new Set(T.days); for (const s of S.sales || []){ const d = Math.floor(s.t / 1440); if (gDate(s.t / 60).getUTCFullYear() === T.y && !have.has(d)){ have.add(d); } } T.days = [...have].sort((a, b) => a - b); }
  const cut = 189996;   // the game minute the terms came (27.10.2026 14:46 UTC)
  if (S.form === 'AS' && T.paid > 0 && (S.formT || 0) < cut){
    const due = Date.UTC(T.y + 1, 2, 15), ms = t => EPOCH + t * 6e4, paidMsgs = (S.msgs || []).filter(m => m.from === ORD.skatt[0] && m.t < cut)
      .map(m => [m.t, +(((m.en || '').match(/^Advance tax for \d{4}: NOK (\d+) taken/) || [])[1] || 0)]).filter(x => x[1] > 0);
    let left = T.paid, rg = 0; for (const [t, x] of paidMsgs){ const k = Math.min(x, left); left -= k; rg += k * BANK.spRate * Math.max(0, due - ms(t)) / 864e5 / 365; }
    if (left > 0) rg += left * BANK.spRate * Math.max(0, due - Date.UTC(T.y, 6, 1)) / 864e5 / 365;   // the rest as paid 1 July
    rg = Math.round(rg); if (rg >= 1){ book('skatt', rg, 'Rentegodtgjørelse fra ' + ORD.skatt[0], 'Interest on tax paid early');
      msg(ORD.skatt[0], 'Forskuddsskatten for ' + T.y + ' (' + kr(Math.round(T.paid)) + ') ble trukket i inntektsåret etter de gamle reglene i spillet, men et aksjeselskap betaler forskuddet 15. februar og 15. april året etter. Du får ' + kr(rg) + ' i rentegodtgjørelse for pengene som ble trukket for tidlig. Forskuddet regnes med, så skatten for ' + T.y + ' betales bare én gang.',
        'The advance tax for ' + T.y + ' (NOK ' + Math.round(T.paid) + ') was taken in the income year under the game\'s old rules, but a company pays its advance on 15 February and 15 April the year after. You get NOK ' + rg + ' in interest for the money taken too early. The advance counts, so the tax for ' + T.y + ' is paid only once.'); }
  }
}
// at midnight: the days at sea with you aboard, the year closed at the new year, the company's books every month, the terms and the
// settlements on their days, and the week's notice before each
function taxTick(H){
  if (!S.tx) txInit(H);
  const T = S.tx, d = gDate(H), mv = vesselById(S.me), mb = mv ? vget(mv, 'boat') : null, day = Math.floor(H / 24);
  if (T.adv == null) T.adv = T.paid || 0;   // a save from before the terms (Økonomi 2, Ø4): the advance paid stands as the year's so far
  taxFix(H);
  if (d.getUTCFullYear() > T.y) txClose(H);
  if (d.getUTCDate() === 1 && S.form === 'AS') book('regnskap', -Math.round(TAX.as.books / 12), 'Regnskapsfører', 'Accountant');
  const y = d.getUTCFullYear(), L2 = (no, en) => S.lang === 'no' ? no : en, B = bankS();
  // the sole proprietor's terms
  const ti = TAX.enkT.findIndex(md => atDay(d, md));
  if (ti >= 0 && S.form !== 'AS'){
    const adv = enkAdv(H), left = TAX.enkT.length - ti, small = adv < TAX.min; if (adv !== T.adv && Math.abs(adv - T.adv) >= 1){ T.adv = adv;
      msg(ORD.skatt[0], 'Forskuddsskatten for ' + y + ' er endret til ' + kr(adv) + ' etter det året ser ut til å gi.', 'The advance tax for ' + y + ' is changed to NOK ' + adv + ' by what the year looks like giving.'); } else T.adv = adv;
    const due = Math.round(small ? (TAX.enkT[ti][0] === 5 ? Math.max(0, adv - T.paid) : 0) : Math.max(0, (adv - T.paid) / left));
    if (due >= 1){ taxPay(due, 'Forskuddsskatt ' + y + ', ' + (ti + 1) + '. termin', 'Advance tax ' + y + ', term ' + (ti + 1)); T.paid += due;
      msg(ORD.skatt[0], (ti + 1) + '. termin av forskuddsskatten for ' + y + ': ' + kr(due) + ' er betalt. Betalt i år: ' + kr(T.paid) + ' av ' + kr(adv) + '.', 'Term ' + (ti + 1) + ' of the advance tax for ' + y + ': NOK ' + due + ' paid. Paid this year: NOK ' + T.paid + ' of ' + adv + '.'); }
  }
  // the settlements and the company's terms for the year before
  const Y = (S.txY || {})[y - 1];
  if (Y && Y.enk && !Y.enk.settled && atDay(d, TAX.enkSettle)){ const E = Y.enk, rest = E.R.sum - E.paid; taxPay(rest, 'Skatteoppgjøret ' + (y - 1), 'Tax settlement ' + (y - 1)); E.settled = true;
    S.taxLast = {y:y - 1, form:'ENK', days:E.days, R:E.R, paid:E.paid, rest};
    msg(ORD.skatt[0], 'Skatteoppgjøret for ' + (y - 1) + ' (enkeltpersonforetak): overskudd ' + kr(E.P) + ', skatt ' + kr(E.R.sum) + (E.R.fd ? ', fiskerfradrag ' + kr(E.R.fd) : '') + (E.R.carry ? ', fremført underskudd ' + kr(E.R.carry) : '') + '. Forskudd betalt ' + kr(E.paid) + '. ' + (rest >= 0 ? 'Restskatt ' + kr(rest) + ' er betalt.' : 'Du får ' + kr(-rest) + ' tilbake.'),
      'The tax settlement for ' + (y - 1) + ' (sole proprietorship): profit NOK ' + E.P + ', tax NOK ' + E.R.sum + '. Paid in advance NOK ' + E.paid + '. ' + (rest >= 0 ? 'NOK ' + rest + ' still owed has been paid.' : 'NOK ' + (-rest) + ' comes back to you.'));
    bankRelease(); }
  if (Y && Y.as && !Y.as.settled){ const A = Y.as, k = TAX.asT.findIndex(md => atDay(d, md));
    if (k >= 0 && (A.terms || 0) <= k){ const due = Math.min(Math.round(asBase(y - 1) / 2), Math.max(0, A.R.sum - A.paid)); A.terms = k + 1; if (due >= 1 && asBase(y - 1) >= TAX.min){ taxPay(due, 'Forskuddsskatt for selskapet ' + (y - 1), 'The company\'s advance tax ' + (y - 1)); A.paid += due;
      msg(ORD.skatt[0], (k + 1) + '. termin av selskapets forskuddsskatt for ' + (y - 1) + ': ' + kr(due) + ' er betalt.', 'Term ' + (k + 1) + ' of the company\'s advance tax for ' + (y - 1) + ': NOK ' + due + ' paid.'); } }
    if (atDay(d, TAX.asSettle)){ const rest = A.R.sum - A.paid; taxPay(rest, 'Skatteoppgjøret for selskapet ' + (y - 1), 'The company\'s tax settlement ' + (y - 1)); A.settled = true;
      S.taxLast = {y:y - 1, form:'AS', days:0, R:A.R, paid:A.paid, rest};
      msg(ORD.skatt[0], 'Skatteoppgjøret for ' + (y - 1) + ' (' + (S.company || 'aksjeselskapet') + '): overskudd ' + kr(A.P) + ', skatt 22 % ' + kr(A.R.sum) + (A.R.carry ? ', fremført underskudd ' + kr(A.R.carry) : '') + '. Forskudd betalt ' + kr(A.paid) + '. ' + (rest >= 0 ? 'Restskatt ' + kr(rest) + ' er betalt.' : 'Selskapet får ' + kr(-rest) + ' tilbake.'),
        'The tax settlement for ' + (y - 1) + ' (the company): profit NOK ' + A.P + ', tax 22 % NOK ' + A.R.sum + '. Paid in advance NOK ' + A.paid + '. ' + (rest >= 0 ? 'NOK ' + rest + ' still owed has been paid.' : 'The company gets NOK ' + (-rest) + ' back.'));
      bankRelease(); } }
  // a week before each payment, its amount and what the tax account holds
  for (const p of taxPlan(H)){ const dd = Math.round((p.t - d.getTime()) / 864e5); if (dd !== TAX.warnD || Math.abs(p.kr) < 1) continue; const K = TAXK[p.kind];
    msg(ORD.skatt[0], K[0] + ' for ' + p.y + ' forfaller ' + dayStr(H + dd * 24).replace(/^\S+ /, '') + ': ' + (p.kr >= 0 ? kr(p.kr) : kr(-p.kr) + ' tilbake') + '. Skattekontoen har ' + kr(Math.round(B.skatt)) + '.',
      K[1] + ' for ' + p.y + ' falls due in a week: ' + (p.kr >= 0 ? 'NOK ' + p.kr : 'NOK ' + (-p.kr) + ' back') + '. The tax account holds NOK ' + Math.round(B.skatt) + '.'); }
}
// founding the company: the share capital stays the company's money, the registration fee goes
function foundAS(){
  if (S.form === 'AS' || S.cash < TAX.as.capital + TAX.as.fee) return false;
  // the sole proprietorship is converted to the company free of tax, with tax effect from 1 January of the year (skatteloven § 11-20; Sticos:
  // «En skattefri omdanning har alltid skattemessig virkning fra 1. januar»): the whole year is the company's, and the advance the sole
  // proprietor paid in it counts as paid (in life the owner has it back at his own settlement; the game has no private economy). Before
  // 28.10.2026 the year was split at the founding.
  book('regnskap', -TAX.as.fee, 'Registrering i Foretaksregisteret', 'Registration of the company');
  S.form = 'AS'; S.formT = S.t; if (!S.company) S.company = (S.boatName || 'Havbris') + ' Fiskeri'; if (!/ AS$/.test(S.company)) S.company += ' AS'; pressPut('as', {type:S.boat.type});
  if (!kvNorsk()) msg(ORD.foretak[0], S.company + ' er registrert med ' + kr(TAX.as.capital) + ' i aksjekapital. Fra i år skattlegges overskuddet i selskapet.', S.company + ' is registered with NOK ' + TAX.as.capital + ' in share capital. From this year the profit is taxed in the company.');
  else msg(ORD.foretak[0], S.company + ' er registrert i Foretaksregisteret med ' + kr(TAX.as.capital) + ' i aksjekapital. Omdanningen har skattemessig virkning fra 1. januar: hele årets overskudd skattlegges med 22 % i selskapet, uten fiskerfradrag, og alt blir i selskapet. Forskuddsskatten du har betalt i år, regnes med. Selskapet fører regnskap, betaler forskudd 15. februar og 15. april året etter, og får skatteoppgjøret i oktober.', S.company + ' is registered with NOK ' + TAX.as.capital + ' in share capital. The conversion has tax effect from 1 January: the whole year\'s profit is taxed at 22 % in the company, without the fisherman\'s deduction, and all of it stays in the company. The advance tax you have paid this year counts. The company keeps books, pays its advance 15 February and 15 April the year after, and gets its settlement in October.');
  return true;
}
const mvaOf = (total, tk) => Math.round((total - tk.pens - tk.prod - tk.forsk - tk.ress - tk.ktrl) * MVA.rate);
// the sales of the last twelve months (kroner, gross) and the registration when they pass the limit
function mvaCheck(total){
  if (S.mva) return false;
  const yr = (S.sales || []).filter(s => s.t > S.t - 365 * 1440).reduce((a, s) => a + (s.total || 0), 0) + total;
  if (yr < MVA.limit) return false;
  S.mva = {t:S.t, org:900000000 + Math.floor(h2(S.t % 100000, 77) * 99999999)};
  if (!kvNorsk()) msg(ORD.foretak[0], 'Salget ditt har passert ' + kr(MVA.limit) + ' på tolv måneder, og foretaket er registrert for MVA. Fra nå legger ' + ORD.salgslag[0] + ' MVA på oppgjøret, og du betaler den videre til staten.', 'Your sales have passed NOK ' + MVA.limit + ' in twelve months, and the business is registered for VAT. From now ' + ORD.salgslag[1] + ' adds VAT to the settlement, which you pass on to the state.');
  else msg(ORD.foretak[0], 'Salget ditt har passert 50 000 kr på tolv måneder. Fisket ditt er registrert som enkeltpersonforetak i Enhetsregisteret, og foretaket er ført i Merverdiavgiftsregisteret. Fra nå legger Fiskesalgslaget 11,11 % MVA på oppgjøret, og du betaler den videre til staten. Se Papirer i Kvote-appen.',
    'Your sales have passed NOK 50,000 in twelve months. Your fishing is registered as a sole proprietorship in the Central Coordinating Register and in the VAT register. From now the sales organisation adds 11.11 % VAT to the settlement, which you pass on to the state. See Papers in the Quota app.');
  return true;
}
function trekkOf(total, len){
  const lag = Math.round(total * TREKK.lag), g = total - lag, r = k => Math.round(g * TREKK[k]);
  const t = {lag, pens:r('pens'), prod:r('prod'), forsk:r('forsk'), ress:r('ress'), ktrl:len >= TREKK.ktrlLen ? r('ktrl') : 0};
  t.sum = t.lag + t.pens + t.prod + t.forsk + t.ress + t.ktrl; return t;
}
function fmInit(){ const F = {n:0, last:-1, kr:0, b:false}; for (const s of S.sales || []){ const d = Math.floor(s.t / 1440); if (d !== F.last){ F.n++; F.last = d; } F.kr += s.total || 0; }
  F.b = !!(S.lic || (S.fleet || []).some(v => v.lic)) || (F.n >= BLADB.days && F.kr >= BLADB.kr); return F; }
function fmLand(total){ if (!kvNorsk()) return; const F = S.fm || (S.fm = fmInit()), d = Math.floor(S.t / 1440); if (d !== F.last){ F.n++; F.last = d; } F.kr += total;
  if (!F.b && F.n >= BLADB.days && F.kr >= BLADB.kr){ F.b = true;
    if (typeof cloudEv === 'function') cloudEv('bladb', {});   /* (steg 153, the funnel: the day blad B is reached, against the first right) */ msg('Fiskeridirektoratet', 'Du er ført på blad B i fiskermanntallet: fiske er hovedyrket ditt. Nå kan du kjøpe en båt med deltakeradgang i lukket gruppe, og Kystfondet kan toppfinansiere det første kjøpet. Se Båthandel under Verft.', 'You are on blad B of the fishermen\'s register: fishing is your main occupation. You can now buy a boat with a closed-group right, and Kystfondet can top up the financing of the first one. See the boat market in the yard.'); } }
const bladB = () => kvNorsk() && !!(S.fm && S.fm.b);
// loans: Kystbanken lends against the fleet; Innovasjon Norge tops up the first closed-group purchase with a risk loan at a higher rate
// (the share and the rate are estimates, not checked against their terms)
const LOANS = {loan:{who:'Kystbanken', rate:0.069}, loanIN:{who:'Kystfondet', rate:0.089}};
const debt = () => (S.loan ? S.loan.bal : 0) + (S.loanIN ? S.loanIN.bal : 0);
const innOK = () => bladB() && !S.inUsed && !S.fleet.some(v => vget(v, 'lic'));
// what the server's check of the kroner reads from a save's summary (HS5b, 27.11.2026; ui/10f-cloud.js saveSum,
// supabase/migrations/20261127120000_cheat_worth.sql): the savings and the tax account together, the loans, every vessel's type and what
// the rights are worth now (each with its structure quotas in full, as vesselValue counts them, and the free ones). The twelve marks of
// 27.11.2026 were all money moved between the accounts, loans paid out and the boat stood in changing: the check saw only S.cash and one
// type. o is S, or a save as it is stored (there the bound vessel's fields are in her row of the fleet, here in S: VKEYS)
function saveWorth(o){
  const F = o.fleet || [], own = (v, k) => v.id === o.cur && o[k] !== undefined ? o[k] : v[k], B = o.bank || {}, H = (o.t || 0) / 60;
  const lv = l => !l ? 0 : licValue(l.extra == null && l.st ? Object.assign({}, l, {extra:l.st.reduce((a, s) => a + (s.kf || 0), 0)}) : l, H);
  let licv = 0; for (const v of F) licv += lv(own(v, 'lic')); for (const f of o.licFree || []) licv += lv(f);
  return {bank:Math.round((B.skatt || 0) + (B.spare || 0)), debt:Math.round((o.loan ? o.loan.bal : 0) + (o.loanIN ? o.loanIN.bal : 0)),
    types:F.slice(0, 40).map(v => String((own(v, 'boat') || {}).type || '')), licv:Math.round(licv)};
}
function takeLoan(amount, months, k){ k = k || 'loan'; const C = LOANS[k], r = C.rate / 12, n = months || 120, O = S[k], bal = (O ? O.bal : 0) + amount;
  S[k] = {bal, rate:C.rate, pay:Math.round(bal * r / (1 - Math.pow(1 + r, -n))), next:O ? O.next : S.t + 30 * 24 * 60}; book('laan', amount, 'Lån fra ' + C.who, 'Loan from ' + C.who);
  msg(C.who, (k === 'loanIN' ? 'Toppfinansieringen er innvilget: risikolån på ' : 'Lånet på ') + Math.round(amount) + ' kr er utbetalt, over ' + Math.round(n / 12) + ' år. Terminbeløp ' + S[k].pay + ' kr.', (k === 'loanIN' ? 'The top-up is granted: a risk loan of NOK ' : 'The loan of NOK ') + Math.round(amount) + ' has been paid out, over ' + Math.round(n / 12) + ' years. Monthly payment NOK ' + S[k].pay + '.'); }
// a sold or traded-in vessel pays off the loans first (Kystbanken's, then Innovasjon Norge's); returns what went to the lenders
function payDown(x){ let left = x; for (const k of ['loan', 'loanIN']){ const L = S[k]; if (!L || left <= 0) continue; const p = Math.min(L.bal, left); L.bal -= p; left -= p; if (L.bal < 1) S[k] = null; } return x - left; }
// what a purchase costs: the trade-in pays off the loans, and only the rest counts as equity. The bank lends up to 80 % of the price
// (Innovasjon Norge 15 % more on the first closed-group boat, so the buyer brings 5 %; set by tests/progweek.py so the entry comes
// with blad B, after about 14 trips), and all loans together stay within 80 % of the fleet with the new boat (plus the top-up).
// why: null, 'notes' (three landing notes first), 'eq' (too little equity) or 'cap' (the fleet carries no more debt)
const INN = 0.15;
// pick (18.12.2026, code- on Discord: «Bør rettes opp i at man selv kan bestemme egenandel»): how much of one's own money goes in, 1 all
// one has but 5 000 kr (as before, the default), 0 the least the bank and the debt cap allow, between them in steps. own is what goes in,
// ownMin..ownMax the span the buyer may choose in (equal when there is no choice: no loan possible, fewer than three notes, or refused)
function deal(price, ti, inn, pick){
  const D = debt(), payoff = Math.min(ti, D), tiNet = ti - payoff, cost = price - tiNet, eqNeed = Math.max(0, price * (inn ? 0.2 - INN : 0.2) - tiNet);
  // (eqMin, 01.12.2026, Aron: 578 333 kr against 577 919 kr in equity, refused as «over 80 % of the fleet»: a loan leaves 5 000 kr in
  // the account, so what you must have is the equity plus those 5 000; short of it the loans ran over the top-up and it read as 'cap')
  const eqMin = eqNeed > 0 ? eqNeed + 5000 : 0;
  const C0 = Math.max(0, S.cash) + bankS().spare, cap = (S.fleet.reduce((a, v) => a + vesselValue(v), 0) - ti + price) * 0.8 + (inn ? price * INN : 0) - (D - payoff);
  const at = own => { const loanNeed = Math.max(0, cost - own), bankL = Math.min(loanNeed, price * 0.8), inL = loanNeed - bankL;
    const why = !loanNeed ? null : S.sales.length < BANK.notes ? 'notes' : C0 + 1 < eqMin ? 'eq' : inL > (inn ? price * INN : 0) + 1 || loanNeed > cap + 1 ? 'cap' : null;
    return {cost, eqNeed, eqMin, loanNeed, bankL, inL, payoff, tiNet, ok:!why, why, inn:!!inn, own, ownMin:own, ownMax:own};   // (inn: whether Kystfondet's top-up was offered; without it inL is only what the bank will not lend, 27.11.2026)
  };
  const ownMax = C0 >= cost ? cost : Math.max(0, C0 - 5000), x = at(ownMax);
  // the least: the equity the bank asks, and enough that all debt stays within the cap; never more than all
  const ownMin = Math.min(ownMax, Math.max(0, eqNeed, cost - Math.max(0, cap)));
  if (!x.ok || cost <= 0 || S.sales.length < BANK.notes || ownMax - ownMin < 1000) return x;
  x.ownMin = ownMin;
  const p = pick == null ? 1 : Math.min(1, Math.max(0, +pick || 0)); if (p >= 1) return x;
  const own = p <= 0 ? ownMin : Math.min(ownMax, Math.max(ownMin, Math.round((ownMin + p * (ownMax - ownMin)) / 1000) * 1000)), y = at(own);
  if (!y.ok) return x;   // (cannot happen with the bounds above; the purchase as before if it does)
  y.ownMin = ownMin; y.ownMax = ownMax; return y;
}
function finance(x, months){ if (x.payoff) payDown(x.payoff); if (x.bankL > 0) takeLoan(x.bankL, months); if (x.inL > 0) takeLoan(x.inL, 120, 'loanIN');
  if (S.cash < x.cost && bankS().spare > 0) bankMove('spare', -(x.cost - S.cash), 'Fra sparekontoen til båtkjøpet', 'From the savings for the vessel');   // the savings are equity
  book('baat', -x.cost, 'Båtkjøp', 'Vessel bought'); }
// ---- an admin's correction: a vessel bought by trade-in, taken back (26.11.2026, Jonas: «Gi han tilbake båten og pengene som om kjøpet
// aldri fant sted»; table fixes, ui/10w-fix.js). The vessel followed is of type d.to and goes back to d.from as delivered (her yard work and
// knife and landing-net tiers went with the hull and are not in the save any more). The refund is what the trade cost: the new type's
// price less what the old hull was taken in for (70 % of her price, as vesselValue), or d.kr when the admin gives it. A right or a motor
// the trade-in also paid for stays sold, and what it was paid stays in the account, so the company is worth what it was before the
// trade, less the interest paid since. The refund pays down the loans first and the rest goes to the account. The yard's jobs ordered
// for the new hull are paid back and taken off the queue, as switchVessel does for the old one. Not for the ocean fleet either way (its
// permit and price are its own). A row done is kept in S.fixDone (id -> what was done), so it is never done twice, also when the
// server was not told. Returns {ok:false, why} when not now: 'done' (this row is done), 'type' (the vessel followed is not of type d.to),
// 'lic' (the vessel followed does not hold the right d.lic), 'port' (not in port), 'hold' (more fish aboard than the old hold takes),
// 'bad' (cannot be done).
function undoBuyKr(to, from){ const A = VESSELS[to], B = VESSELS[from]; if (!A || !B || A.cls === 'hav' || B.cls === 'hav') return null; return Math.max(0, Math.round(A.price - B.price * 0.7)); }
// (27.11.2026, Julian: the boat was bought with a right in the closed group, buylic, and the right and its loan stayed when the boat was
// taken back.) d.lic: the right bought with her goes back to the owners ashore (regFree, as when a right goes with the old boat in a
// trade-in), the open group's quota comes back with what was fished in it this year (openUsedLoad), and what the right cost is paid back:
// d.licKr, or its value at the hour of the purchase (d.licAt, the real time it was bought, ISO; licValue at that game hour, with the
// world's stock as the game has it), or else what it is worth now. A row may hold the boat (from, to), the right (lic) or both.
// d.inn (27.11.2026, Julian: the boat with the right had used Innovasjon Norge's top-up, S.inUsed, which is given once, on the first
// closed-group boat; with the purchase undone the next one asked for 20 % equity instead of 5 %): the top-up is his to use again.
// d.upg {key: level} (27.11.2026, Julian: the yard's rebuilds on the old hull, a drying room and better bunks, went with her in the
// trade-in and did not come back with the type): put back on the boat, never lower than she has. d.gearKr: gear bought for the new boat
// that she no longer has or he already had, paid back (book 'redskap'), the loans first like the rest.
const undoLicH = at => { const ms = Date.parse(at); return isFinite(ms) ? Math.max(0, (ms - WORLD_T0) * GAME_RATE / 60000) / 60 : null; };
// ---- an admin's correction after a save was written in from outside the game (30.11.2026; Jonas, about an account that wrote
// 777 777 777 kr into its save and bought a 15 m vessel with a right and an autoliner for it: «A», the company back to what it was before:
// the vessel, the cash and the loan the books show, read by the admin). The automatic way (steg 176, the server puts the last whole save
// back) needs a kept save from before; this is for the account that has none. d = {id, type, cash, loan, port?}: every vessel leaves the
// company (the rights back to the register, her gear and her crew with her, as when a vessel is sold), one of type as delivered lies in the
// home port, the savings and the tax account are emptied, the loans are set to d.loan in Kystbanken, and the cash to d.cash. The cash
// moves in the books as one posting, so the chain of balances stays whole
function resetWhy(d){
  if (!d || !VESSELS[d.type] || VESSELS[d.type].cls === 'hav' || !(d.cash >= -1e9 && d.cash <= 1e9) || !(d.loan == null || (d.loan >= 0 && d.loan <= 1e9))) return 'bad';
  if (d.id != null && S.fixDone && S.fixDone[d.id]) return 'done';
  return null;
}
function resetApply(d){
  const why = resetWhy(d); if (why) return {ok:false, why};
  const old = S.fleet.slice(), b0 = S.boat, name = S.boatName;
  const home = (d.port && portById(d.port)) || portById(S.home || HOME0) || (b0.port && portById(b0.port)) || nearestPort(b0.pos);
  if (!home) return {ok:false, why:'port'};
  storeVessel(curVessel()); const nv = newVesselObj(d.type, home.id, null); if (name) nv.boatName = name;
  S.me = nv.id; bindVessel(nv);
  let rights = 0;
  for (const v of old){ const lic = v.lic; if (lic && typeof regFree === 'function'){ regFree(lic.id); rights++; }
    if (S.mkt && S.mkt.del) S.mkt.del = S.mkt.del.filter(x => x.vid !== v.id);
    vesselGone(v); S.fleet.splice(S.fleet.indexOf(v), 1); }
  for (const f of S.licFree || []){ if (typeof regFree === 'function') regFree(f.id); rights++; } S.licFree = [];
  if (S.turer){ S.turer.act = (S.turer.act || []).filter(m => m.vid === nv.id); }
  const B = bankS(), had = Math.round(S.cash + B.spare + B.skatt), debt0 = Math.round(debt());
  if (B.spare > 0) bankMove('spare', -B.spare, 'Korrigering: sparekontoen', 'Correction: the savings'); if (B.skatt > 0) bankMove('skatt', -B.skatt, 'Korrigering: skattekontoen', 'Correction: the tax account');
  B.spare = 0; B.skatt = 0; S.loanIN = null;
  const L = Math.round(d.loan || 0), r = LOANS.loan.rate / 12;
  S.loan = L > 0 ? {bal:L, rate:LOANS.loan.rate, pay:Math.round(L * r / (1 - Math.pow(1 + r, -120))), next:S.t + 30 * 24 * 60} : null;
  const kr = Math.round(d.cash - S.cash); if (kr) book('baat', kr, 'Korrigering: rederiet satt tilbake', 'Correction: the company set back');
  (S.fixDone || (S.fixDone = {}))[d.id] = {ok:true, type:d.type, cash:Math.round(S.cash), loan:L, had, debt0, vessels:old.length, rights, port:home.id, t:S.t};
  return S.fixDone[d.id];
}
function undoBuyWhy(d){
  const boat = !!(d && (d.from || d.to)), lic = !!(d && d.lic), inn = !!(d && d.inn), upg = !!(d && d.upg && Object.keys(d.upg).length), gear = !!(d && d.gearKr), sea = !!(d && d.sea);
  if (!d || (!boat && !lic && !inn && !upg && !gear && !sea)) return 'bad';
  if (upg && Object.keys(d.upg).some(k => !UPGS[k] || !(d.upg[k] >= 1) || d.upg[k] > UPGS[k].steps.length)) return 'bad';
  if (gear && !(d.gearKr > 0)) return 'bad';
  if (boat && (!VESSELS[d.from] || !VESSELS[d.to] || d.from === d.to || VESSELS[d.from].cls === 'hav' || VESSELS[d.to].cls === 'hav')) return 'bad';
  if (d.id != null && S.fixDone && S.fixDone[d.id]) return 'done';
  if (boat && S.boat.type !== d.to) return 'type';
  if (lic && !(S.lic && S.lic.id === d.lic)) return 'lic';
  if (!S.boat.port || S.boat.sale || S.order) return 'port';
  if (boat && (S.cargo || []).reduce((a, c) => a + c.kg, 0) > VESSELS[d.from].holdCap) return 'hold';
  if (boat && !(d.kr != null ? d.kr >= 0 : undoBuyKr(d.to, d.from) != null)) return 'bad';
  return lic && d.licKr != null && !(d.licKr >= 0) ? 'bad' : null;
}
function undoBuyApply(d){
  const why = undoBuyWhy(d); if (why) return {ok:false, why};
  const b = S.boat, boat = !!(d.from || d.to);
  let kr = 0, jobs = 0, licKr = 0, offKr = 0;
  if (boat){
    kr = d.kr != null ? Math.round(d.kr) : undoBuyKr(d.to, d.from);
    // the yard's jobs on this hull, paid back as switchVessel pays back the old hull's
    const hullJobs = (S.jobs || []).filter(j => ['eng', 'hold', 'upg', 'prop'].includes(j.kind));
    for (const j of hullJobs){ const st = j.kind === 'eng' ? ENGUP[j.lv - 1] : j.kind === 'hold' ? HOLDUP[j.lv - 1] : j.kind === 'prop' ? PROPUP[j.lv - 1] : UPGS[j.u] && UPGS[j.u].steps[j.lv - 1];
      const back = j.kr > 0 ? j.kr : st ? upPrice(st.pc, st.min) : 0; if (back > 0){ book('verft', back, 'Tilbakebetalt: ' + (j.no || ''), 'Paid back: ' + (j.en || '')); jobs += back; } }
    if (hullJobs.length) S.jobs = S.jobs.filter(j => !hullJobs.includes(j));
    b.type = d.from; delete b.engLv; delete b.propLv; delete b.holdLv; delete b.upg; delete b.liv; delete b.call;
    // what does not suit the boat she is again is taken off and paid back at what it cost, with its tiers, as potsUnfit and the yard pay a
    // fitting that does not suit (Brisen98 15.12.2026: the pot hauler bought for the kyst21 was taken off the havsjark and not paid; the
    // check found the net hauler and the sonar taken off a wooden boat the same way). The reels over what she holds are paid one by one
    for (const q of Object.keys(EQUIP)){ const E = EQUIP[q]; if (E.tiers || E.of || !S.equip[q]) continue;
      const n0 = E.multi ? +S.equip[q] || 0 : 1, keep = E.multi ? Math.min(n0, VESSELS[d.from].jukseMax || 0) : equipFits(q, d.from) ? 1 : 0, gone = n0 - keep; if (gone <= 0) continue;
      let sum = (E.price || 0) * gone; const T = E.lvk && EQUIP[E.lvk] && EQUIP[E.lvk].tiers;
      if (T){ for (let i = 1; i < equipLv(E.lvk, S.equip, null); i++) sum += T[i].kr * (T[i].per ? gone : 1); if (!keep) delete S.equip[E.lvk]; }
      S.equip[q] = E.multi ? keep : false; if (sum > 0){ book('redskap', sum, 'Tilbakebetalt: ' + E.name.no, 'Paid back: ' + E.name.en); offKr += sum; } }
  }
  // d.sea: her crab pots in the sea (drifted too) when she has no room for pots, taken up and paid at the full price, as potsUnfit pays
  // those aboard (Brisen98: two strings set from the kyst21, which the havsjark can neither hold nor haul; the wrasse pots have their own room)
  let seaN = 0, seaKr = 0;
  if (d.sea && rigNoRoom('teine')) for (const s of (S.sets || []).filter(x => x.vid === S.cur && x.kind === 'teine' && !isLepSet(x))){
    seaN += s.n || 0; seaKr += (POTS[s.pot] || POTS.big).price * (s.n || 0); S.sets.splice(S.sets.indexOf(s), 1);
    const e = (S.gearLog || []).find(x => x.id === s.id); if (e){ e.tHaul = S.t; e.lost = null; } }   // (the log: taken up, not lost)
  if (seaKr > 0) book('redskap', seaKr, 'Teiner tatt opp av sjøen', 'Pots taken up from the sea');
  if (d.lic){
    const H = d.licAt ? undoLicH(d.licAt) : null; licKr = d.licKr != null ? Math.round(d.licKr) : licValue(S.lic, H != null ? H : undefined);
    regFree(S.lic.id); S.lic = null; freshQuota(); openUsedLoad();
  }
  const inn = !!(d.inn && S.inUsed); if (d.inn) delete S.inUsed;
  const upgs = []; if (d.upg) for (const k in d.upg){ b.upg = b.upg || {}; if ((b.upg[k] || 0) < d.upg[k]){ b.upg[k] = d.upg[k]; upgs.push(k); } }
  const gearKr = d.gearKr > 0 ? Math.round(d.gearKr) : 0;
  applyVessel(); S.equip.jukse = Math.min(S.equip.jukse || 0, BOAT.jukseMax || 0);
  b.fuel = Math.min(b.fuel || 0, BOAT.fuelCap); b.ice = Math.min(b.ice || 0, BOAT.iceCap || 0);
  while (S.crew.length > BOAT.crewMax) S.crew.pop();
  const debt0 = debt(), all = kr + licKr + gearKr + offKr + seaKr;
  if (kr > 0) book('baat', kr, 'Båtkjøpet angret', 'Vessel purchase undone');
  if (licKr > 0) book('baat', licKr, 'Hjemmelen fra båtkjøpet tilbake til registeret', 'The right from the vessel purchase back to the register');
  if (gearKr > 0) book('redskap', gearKr, 'Utstyr fra båtkjøpet tilbakebetalt', 'Gear from the vessel purchase paid back');
  const paid = Math.min(debt0, Math.max(0, all)), off = paid > 0 ? payDown(paid) : 0; if (off > 0) book('avdrag', -off, 'Lånene innfridd med tilbakebetalingen', 'Loans paid off with the refund');
  const r = {ok:true, kr:all, boatKr:kr, licKr, gearKr, offKr, seaN, seaKr, upgs, lic:d.lic || null, inn, off, jobs, cash:Math.round(S.cash), debt:Math.round(debt())};
  if (d.id != null){ S.fixDone = S.fixDone || {}; S.fixDone[d.id] = {...r, t:S.t}; }
  return r;
}
function lenGroup(){ const L = BOAT.len || 5.8; return L < 8 ? 0 : L < 10 ? 1 : 2; }
function codLimits(H){ if (H == null) H = S.t / 60; if (!kvNorsk()) return {max:Infinity, guar:Infinity}; if (S.lic){ const c = licQ(S.lic, H).torsk + codFlex(H); return {max:c, guar:c}; } const O = yearQuota(yearH(H)).open, g = lenGroup(), A = openAdd(H), base = {max:(O.max[g] + openMaxAdd(H)) * 1000, guar:O.guar[g] * 1000};
  // the open group: § 21's quota for the vessel's length, and on top of it the coastal-fishing scheme and the age addition (J-161-2026 §§ 22 and 23; 03d-quota.js openAdd)
  return {max:base.max + A.sum, guar:base.guar + A.sum, base, add:A}; }
// the open group's maximum-quota fishing is stopped when the group quota is estimated fished (the stop and the raises are worked out in
// 03d-quota.js); after the stop only the guaranteed quota is left. A closed-group vessel quota is never stopped.
function codOpen(H){ if (S.lic || !kvNorsk()) return true; const sd = codStopDoy(yearH(H)); return sd == null || doyH(H) < sd; }
function codLimitNow(H){ const l = codLimits(H); return codOpen(H) ? l.max : l.guar; }
// ---- haill: luck from the quay. Fresh goods: full effect for two days, fading to nothing on day seven. Sold for real money only (test mode now) or won at the pub. ----
// Two kinds (the user's list 04.10.2026), bought (for real money; a test now) or won at the pub, and kept in a store until you switch one
// on yourself: never by itself. Haill is fresh the first 24 hours (+100 % luck on every species), then «mellomhaill» to 48 hours
// (+50 %) and «gammelhaill» to 72 hours (+25 %), gone after that. Luksushaill puts 24 hours at +200 % in front (gone after 96 hours).
// Game hours (Jonas 05.10.2026).
// The luck multiplies what every gear catches (the jig, line, nets and pots). The halibut luck is gone.
const HAILL = {
  haill:{no:'Haill', en:'Luck', nok:39, steps:[[24, 1], [48, 0.5], [72, 0.25]], d:{no:'Dobbel fiskelykke et helt døgn! Fersk haill gir +100 % fiskelykke på alle arter i 24 timer, så alt redskapet ditt fanger dobbelt så mye. Etterpå holder den seg som mellomhaill (+50 %) i 24 timer og gammelhaill (+25 %) i 24 timer til: tre døgn med ekstra fangst.', en:'Double luck for a whole day! Fresh luck gives +100% luck on every species for 24 hours, so all your gear catches twice as much. After that it lasts as middle luck (+50%) for 24 hours and old luck (+25%) for 24 more: three days of extra catch.'}},
  luksus:{no:'Luksushaill', en:'Luxury luck', nok:79, steps:[[24, 2], [48, 1], [72, 0.5], [96, 0.25]], d:{no:'Tredobbel fiskelykke det første døgnet! Luksushaill gir +200 % fiskelykke i 24 timer. Så følger fersk haill (+100 %), mellomhaill (+50 %) og gammelhaill (+25 %) i 24 timer hver: fire døgn med ekstra fangst, og mest av alt når du trenger det.', en:'Triple luck the first day! Luxury luck gives +200% luck for 24 hours. Then come fresh luck (+100%), middle luck (+50%) and old luck (+25%) for 24 hours each: four days of extra catch, the most when you need it.'}}
};
// the thank-you for feedback that helped the game (Jonas 06.10.2026: «12 spilltimer med 100% "haill" i belønning om tilbakemeldingen er
// av verdi for utviklingen av spillet. Haillet skal ikke gradvis miste effekt …, det skal vare 12timer, så ferdig»): +100 % for 12 game
// hours and then gone, with no weaker stages. Never sold: only the server gives it (supabase/migrations/20261006140000_feedback_reward.sql,
// ui/10i-shop.js shopClaim), into the store like the others.
HAILL.takk = {no:'Takk-haill', en:'Thank-you luck', nok:0, reward:true, steps:[[12, 1]], stage:['Takk-haill', 'Thank-you luck'],
  d:{no:'Takk for tilbakemeldingen! Takk-haill gir +100 % fiskelykke på alle arter i 12 timer, hele tida like sterk, og så er den borte.', en:'Thank you for your feedback! Thank-you luck gives +100 % luck on every species for 12 hours, as strong all the time, and then it is gone.'}};
// haill in packs (Jonas 16.11.2026: «husk at haill er basert på det at det er best når det er ferskt, altså første døgnet for så å gradvis
// dabbe av»): the same haill, more of them, each switched on when the player wants (the server gives one grant each, n in the product)
const HAILL_PACKS = {h1:{n:1, nok:39}, h3:{n:3, nok:99}, h8:{n:8, nok:229, best:true}};   // (raised 16.11.2026 with the trims)
// the season pack («Jeg er også enig i at en samlepakke kan være et alternativ»): its content known before it is bought, no chance in it
const PACKS = {sesong:{nok:249, haill:4, trim:'t24', skip:'s24', no:'Sjøværspakken', en:'The fishing trip pack'},   // (renamed: Jonas 16.11.2026, «et sjøvær [er] en fisketur eller fangstekspedisjon på sjøen»; the key stays)
  // Black Week (Jonas 27.11.2026, docs/planer/svart-fredag.md: a bigger pack, no price put down, «Bare Black Week»): sold till the end
  // of Monday 30.11.2026 Norwegian time (until, ms; the server refuses it from the same moment, products.data.until) and never
  // prolonged. day is the last day as the card says it: a date in words, no clock that counts
  blackweek:{nok:499, haill:10, trim:'t72', skip:'s72', no:'Black Week-pakken', en:'The Black Week pack', until:Date.UTC(2026, 10, 30, 23), day:['mandag 30.11', 'Monday 30 Nov']}};
const packOn = (P, ms) => !!P && (P.until == null || ms < P.until);   // is the pack on sale at the moment ms (the world's clock, worldNow)
// («bw0» in the address, the tests' games, tests/_env.py: an offer that is there or not by the day the test runs is off, so a test says
// the same before and after its end; tests/bwtest.py puts it on round its own «now»)
if (typeof location !== 'undefined' && /(^|[#,])bw0(?![\w=])/.test(location.hash || '')) PACKS.blackweek.until = 0;
// what the content of a pack costs otherwise, the cheapest way the shop sells it: the haill in the packs of 1, 3 and 8 that give the
// same number for the least (27.11.2026; before: every haill at the single price, which said more was saved than a player who would
// have bought the pack of 8 beside it saves). «Spar X %» and «Du sparer N kr» are reckoned from this and nothing else
const haillCheapest = n => { const c = [0]; for (let i = 1; i <= n; i++){ c[i] = Infinity; for (const k in HAILL_PACKS){ const X = HAILL_PACKS[k]; if (X.n <= i) c[i] = Math.min(c[i], c[i - X.n] + X.nok); } } return c[n]; };
const packWorth = P => haillCheapest(P.haill) + BOOSTS[P.trim].nok + SKIP[P.skip].nok;
const HAILL_STAGE = [[2, 'Luksushaill', 'Luxury luck'], [1, 'Fersk haill', 'Fresh luck'], [0.5, 'Mellomhaill', 'Middle luck'], [0.25, 'Gammelhaill', 'Old luck']];
const haillAge = () => S.haill ? (S.t - S.haill.t0) / 60 : 1e9;   // hours since it was switched on
function haillBoost(){ const h = S.haill, X = h && HAILL[h.type]; if (!X) return 0; const a = haillAge(); for (const [t, v] of X.steps) if (a < t) return v; return 0; }
function haillLeft(){ const h = S.haill, X = h && HAILL[h.type]; return X ? Math.max(0, X.steps[X.steps.length - 1][0] - haillAge()) : 0; }   // hours till it is gone
function haillStage(){ const v = haillBoost(), X = S.haill && HAILL[S.haill.type]; if (v > 0 && X && X.stage) return {v, no:X.stage[0], en:X.stage[1]};
  const s = HAILL_STAGE.find(x => x[0] === v); return s ? {v, no:s[1], en:s[2]} : null; }
function haillF(){ return haillBoost() > 0 ? 1 : 0; }   // luck aboard or not
function luck(sp){ return 1 + haillBoost(); }
// the room in the gear while the haill lasts (Jonas 06.11.2026, «Mer plass i redskapet»: the haill promises «alt redskapet ditt fanger
// dobbelt så mye», but a full net or line takes no more, so over a long soak the haill gave far less, 6 nets 24 h x1.3): the nets', the
// lines' and the pots' room grows with the luck, read every hour as the luck is, so the gear takes the same multiple all through the soak
function haillCap(){ return 1 + haillBoost(); }
// a purchase or a pub prize goes into the store; switching one on takes it from there (and replaces the one aboard).
// The store is two things since HS2 (10.11.2026, docs/planer/haill-saldo.md): S.haillInv, the numbers the game keeps itself (the pub,
// the chapters), and S.haillSrv = [{id, type}], a copy of the haill the server holds unused for this player (bought, the welcome gift,
// the thank-you; supabase/migrations/20261110180000_haill_use.sql). The copy is replaced by what the server says at every claim
// (ui/10i-shop.js shopClaim), so a save that goes on without it loses nothing. S.haillUsed is the ids switched on here (the last 200,
// never shown again whatever the server says), S.haillQ the ones the server is not told of yet (switched on with no network, Jonas
// 10.11.2026 «V1: A»: at once, and the server hears when the network is back), and S.haillOld the ids of haill from the server that
// went into S.haillInv (a page from before HS2, or a server from before it), which must never be counted again from the server.
function haillInit(){ if (!S.haillInv) S.haillInv = {haill:0, luksus:0};
  if (!S.haillSrv){ S.haillSrv = []; S.haillOld = (S.shopGiven || []).slice(); }
  if (!S.haillUsed) S.haillUsed = []; if (!S.haillQ) S.haillQ = []; if (!S.haillOld) S.haillOld = []; if (!S.haillT) S.haillT = {}; }
// The haill aboard when the server has answered (HS4, 11.11.2026, docs/planer/haill-saldo.md: the server is the truth, the save only a
// copy; ui/10i-shop.js srvApply). loc: the one in the save; srv: the haill the server has as switched on last ({id, type, t0}, t0 in
// the game's own minutes) or null; wait: the server is not told of loc yet (switched on with no network, V1 A), so loc stands until
// it has answered. Else it is the server's, whatever the save says: one the server does not know is gone, and so is one whose
// minute was moved. (One that has run out is kept as it is: it gives nothing, haillBoost)
function haillFromSrv(loc, srv, wait){
  if (wait && loc) return loc;
  if (srv && HAILL[srv.type] && typeof srv.t0 === 'number' && isFinite(srv.t0)) return {type:srv.type, t0:srv.t0, how:'srv', id:srv.id};
  return null;
}
// A minute on the server's clock as the game's own, and back (srvNow: the server's minute in the same answer). On the one clock they
// are the same minute; without it (a local test server, its own clock from 0) only the age is kept
function srvToT(m, srvNow, t, world){ return world ? m : t - (srvNow - m); }
function tToSrv(m, srvNow, t, world){ return world ? m : srvNow - (t - m); }
// The trim on one boat, or the Skippertak, as the server's grants say (HS4): every one delivered, in that order, as if each came on
// when it was delivered (boostBack from nothing), and null when the end has passed. What the save says does not count
function boostSrv(list, stack, now){ const c = boostBack(null, (list || []).slice().sort((a, b) => a.at - b.at), stack); return c && c.until > now ? c : null; }
// the server's unused haill as the copy: the grants that are haill of a kind the game knows, none of the used ids, each once, oldest first
function haillMirror(list, used){ const seen = new Set(used || []), out = [];
  for (const g of list || []){ const d = (g && g.data) || {}; if (!g || g.id == null || seen.has(g.id) || d.give !== 'haill' || !HAILL[d.type]) continue; seen.add(g.id); out.push({id:g.id, type:d.type}); }
  return out.sort((a, b) => a.id - b.id); }
// what the Luck app shows of each kind: the game's own and the server's together
function haillStock(inv, srv, used){ const n = {haill:0, luksus:0, takk:0}, u = new Set(used || []), seen = new Set();
  for (const k in n) n[k] = Math.max(0, Math.floor((inv || {})[k]) || 0);
  for (const x of srv || []) if (x && n[x.type] != null && !u.has(x.id) && !seen.has(x.id)){ seen.add(x.id); n[x.type]++; }
  return n; }
// (id: a grant the server keeps, into the copy; without one into the game's own numbers)
function giveHaill(type, how, id){
  if (id != null){ haillInit(); if (S.haillUsed.includes(id) || S.haillSrv.some(x => x.id === id)) return; S.haillSrv.push({id, type}); S.haillSrv.sort((a, b) => a.id - b.id); }
  else { const inv = S.haillInv || (S.haillInv = {haill:0, luksus:0}); inv[type] = (inv[type] || 0) + 1; }
  log('Ny ' + HAILL[type].no.toLowerCase() + ' i beholdningen. Aktiver den i Haill-appen når du vil.', 'New ' + HAILL[type].en.toLowerCase() + ' in store. Switch it on in the Luck app when you like.'); }
// the game's own first (it can be lost with the save, the server's cannot), else the oldest from the server: on at once, and the server told
function useHaill(type){ const inv = S.haillInv || {}; let how = 'inv', hid = null;
  if (inv[type] > 0) inv[type]--;
  else { const srv = S.haillSrv || [], u = S.haillUsed || (S.haillUsed = []), i = srv.findIndex(x => x.type === type && !u.includes(x.id)); if (i < 0) return false;
    const id = srv.splice(i, 1)[0].id; u.push(id); if (u.length > 200) u.splice(0, u.length - 200); (S.haillQ || (S.haillQ = [])).push(id); how = 'srv'; hid = id; }
  // (the minute goes to the server with the id, HS4 haill_on)
  S.haill = {type, t0:boostT(), how}; if (hid != null){ S.haill.id = hid; (S.haillT || (S.haillT = {}))[hid] = S.haill.t0; }
  log(HAILL[type].no + ' er aktivert.', HAILL[type].en + ' is switched on.');
  if (how === 'srv' && typeof haillTell === 'function') haillTell(true);
  return true; }
// the pub: one round per evening between 15:00 and 03:00, NOK 1000
const PUB_COST = 1000;
const PUB_WHEEL = [['tom', 20], ['haill', 6], ['tom', 20], ['rykte', 25], ['haill', 6], ['tom', 20], ['luksus', 3]];   // the halibut luck is gone (04.10.2026)
// game hour 0 is 06:00 on the clock (EPOCH), so an evening that opens at 15:00 starts at game hour 9 + 24·n
const EPOCH_HR = new Date(EPOCH).getUTCHours();
function pubEvening(H){ return Math.floor((H + EPOCH_HR - 15) / 24); }
function pubOpen(H){ const hr = gDate(H).getUTCHours(); return hr >= 15 || hr < 3; }
// the hold (borrowed deck tubs from «Kaffe på kaia» are gone since 01.10.2026)
// the room for fish: freight for a mission goes on deck first (schema v2 deckCargo, docs/batplan.md del 8) and takes hold room only beyond that (09g-turer.js)
function capHold(){ const c = typeof cargoKg === 'function' ? cargoKg() : 0; return Math.max(0, BOAT.holdCap - Math.max(0, c - (BOAT.deckCargo || 0))); }
// the room for more freight: what is left on deck, and what is left beside the catch
function cargoRoom(){ const c = typeof cargoKg === 'function' ? cargoKg() : 0; return Math.max(0, (BOAT.deckCargo || 0) - c) + Math.max(0, capHold() - holdLoad()); }
// loading or landing freight takes its time (Jonas 17.10.2026): a crane lifts 200 kg a minute a tonne of lift; by hand it is pieces under 60 kg, 60 kg a minute a person
function cargoMin(kg){ const hands = Math.max(1, handsAboard()); return Math.max(5, Math.ceil(kg / (BOAT.crane ? 200 * BOAT.crane : 60 * hands))); }
// ---- the daily login bonus: each real calendar day you open the game adds a point to a bonus on the fish price; each day
// you stay away takes three off, never below zero. No ceiling for now (decided 30.09.2026); change STREAK to add one. ----
const STREAK = {step:1, decay:3, max:Infinity};
function streakState(){ return S.streak || (S.streak = {last:null, pct:0, days:0, best:0}); }
function streakPct(){ return streakState().pct; }
function streakTouch(){
  const st = streakState(), today = dayKey(); if (st.last === today) return null;
  const gap = st.last ? dayNum(today) - dayNum(st.last) : 1; if (gap <= 0) return null;   // the clock went back: nothing happens
  const before = st.pct, lost = Math.min(before, STREAK.decay * (gap - 1));
  st.pct = Math.min(STREAK.max, before - lost + STREAK.step); st.days++; st.best = Math.max(st.best, st.pct); st.last = today;
  const r = {before, lost, pct:st.pct, missed:gap - 1}; STREAK.now = {day:today, pct:st.pct, days:st.days};   // (today's, for «Mens du var borte», ui/08-actions.js)
  if (r.missed > 0 && lost > 0) log('Innloggingsbonus: du var borte ' + r.missed + (r.missed > 1 ? ' dager' : ' dag') + ', og bonusen falt ' + lost + ' %. Dagens innlogging gir 1 %, så nå er den ' + st.pct + ' %.',
    'Login bonus: you were away ' + r.missed + ' day' + (r.missed > 1 ? 's' : '') + ' and the bonus fell ' + lost + ' %. Today\'s login adds 1 %, so it is now ' + st.pct + ' %.');
  else log('Innloggingsbonus: ' + st.pct + ' % ekstra på fiskeprisen.', 'Login bonus: ' + st.pct + ' % extra on the fish price.');
  return r;
}
// ---- cold: effective temperature from air temperature and wind, plus wet from rain, snow and spray. Cold, wet hands fish worse;
// oilskins keep you dry, a thermal suit keeps you warm, and everyone aboard needs their own ----
const CLOTHES = {olje:{no:'Oljehyre', en:'Oilskins', price:1290, d:{no:'Jakke og bukse som holder deg tørr i regn og sjøsprøyt.', en:'Jacket and trousers that keep you dry in rain and spray.'}},
                 varme:{no:'Varmedress', en:'Thermal suit', price:3490, d:{no:'Flytedress som holder deg varm i kulde og vind.', en:'Flotation suit that keeps you warm in cold and wind.'}}};
function effTemp(H){ const T = airTemp(H), v = windAt(H) * 3.6; return (T > 10 || v < 4.8) ? T : 13.12 + 0.6215 * T - 11.37 * Math.pow(v, 0.16) + 0.3965 * T * Math.pow(v, 0.16); }
function coldPen(H, hs){
  const cold = clamp((5 - effTemp(H)) / 25, 0, 1), wet = Math.max(precipAt(H), sstep(0.6, 1.8, hs == null ? hsAt(S.boat.pos, H) : hs));
  // (the sets of clothes go round those aboard: you, if you are, and the crew on this trip, not those ashore or off)
  const people = Math.max(1, (meAboard() ? 1 : 0) + crewAboard(H).length), c = S.clothes || {}, o = Math.min(1, (c.olje || 0) / people), w = Math.min(1, (c.varme || 0) / people);
  const pen = (kc, kw) => Math.min(0.5, 0.35 * cold * kc + 0.15 * wet * kw);
  return pen(1, 1) * (1 - o) * (1 - w) + pen(0.85, 0.2) * o * (1 - w) + pen(0.3, 0.6) * w * (1 - o) + pen(0.25, 0.15) * o * w;
}
// ---- orders from buyers and customers: species, amount, quality, deadline and a price premium; reputation builds with each buyer ----
const CUSTOMERS = [
  {id:'mh', no:'Mottaket på Husøy', port:'husoy', sp:['torsk', 'sei', 'hyse'], big:true, q:'A'},
  {id:'ms', no:'Mottaket i Senjahopen', port:'senjahopen', sp:['sei', 'torsk', 'hyse'], big:true, q:'A'},
  {id:'mg', no:'Mottaket i Gryllefjord', port:'gryllefjord', sp:['torsk', 'sei', 'lange', 'brosme'], big:true, q:'B'},
  {id:'mb', no:'Mottaket i Botnhamn', port:'botnhamn', sp:['torsk', 'hyse', 'sei'], big:true, q:'A'},
  {id:'fb', no:'Fiskebutikken på Finnsnes', port:'botnhamn', sp:['hyse', 'torsk', 'lyr'], big:false, q:'E'},
  {id:'ht', no:'Hotellet på Finnsnes', port:'botnhamn', sp:['lyr', 'kveite', 'torsk'], big:false, q:'E'},
  {id:'rs', no:'Restauranten i Senjahopen', port:'senjahopen', sp:['kveite', 'lyr', 'uer'], big:false, q:'E'},
  {id:'mso', no:'Mottaket på Sommarøy', port:'sommaroy', sp:['torsk', 'sei', 'hyse'], big:true, q:'A'},
  {id:'mbr', no:'Mottaket i Brensholmen', port:'brensholmen', sp:['torsk', 'hyse', 'sei'], big:true, q:'A'},
  {id:'mto', no:'Mottaket i Torsken', port:'torsken', sp:['torsk', 'sei', 'lange', 'brosme'], big:true, q:'B'},
  {id:'mfr', no:'Mottaket i Frovåg', port:'frovag', sp:['torsk', 'hyse', 'sei'], big:true, q:'A'}
];
const QN = {E:{no:'Ekstra', en:'Extra'}, A:{no:'A eller bedre', en:'A or better'}, B:{no:'B eller bedre', en:'B or better'}};
function gradeOk(g, q){ return q === 'E' ? g === 'E' : q === 'A' ? (g === 'E' || g === 'A') : (g === 'E' || g === 'A' || g === 'B'); }
function ordState(){ return S.orders || (S.orders = {offers:[], active:[], done:[], seq:0}); }
// the customers that post orders to you: those within 60 km of the home harbour or 40 km of the boat (a start along the coast,
// 05.10.2026: the coast's plants are customers too, 06b-coastports.js); from Senja, all of Senja's own as before
function custNear(c){
  const q = portById(c.port), home = portById(S.home || HOME0); if (!q) return false;
  if (!c.coastal && !(home && home.coastal)) return true;
  return (home && dist(q.p, home.p) < 60) || dist(q.p, S.boat.pos) < 40;
}
function repOf(id){ return (S.rep && S.rep[id] != null) ? S.rep[id] : 50; }
// Greenland halibut is ordered in the direct fishery, until the stop is announced, by a boat that may fish it and has line or nets
function bkOrderable(H){ const s = kvNorsk() ? bkSeason(yearH(H)) : null, g = S.pgear; return (s ? H >= s.open && H < s.notice && bladB() && BOAT.len < 28 : RB.sesong('blakveite', null, H)) && !!g && (!!(g.nets && g.nets.length) || ['bank', 'hyse'].some(k => g.lines && g.lines[k] && g.lines[k].n > 0)); }
// every plant north of 62° N orders it (Jonas 07.10.2026: «Alle mottak skal kunne ta i mot blåkveite»); on another coast those that take it in
function bkPlant(id){ const q = portById(id); return !!(q && q.mottak !== false && RB.kvote.blakveite(q.p, !!(q.mk && q.mk.sp && q.mk.sp.blakveite))); }
function custSp(c){ return c.big && bkPlant(c.port) && !c.sp.includes('blakveite') ? c.sp.concat('blakveite') : c.sp; }
function spCatchable(sp, H){ if (SPECIES[sp].npc) return false; if (sp === 'blakveite') return bkOrderable(H); if (sp === 'kveite' && kveiteClosed(H)) return false; if (sp === 'uer' && !uerOpen(H)) return false; if (sp === 'kveite' && !S.boat.kgear) return false;
  const s = SPECIES[sp]; let a = seasonal(s.av, H); if (sp === 'torsk') a += seasonal(s.skrei, H); return a >= 0.6; }
function ordersTick(H){
  const O = ordState();
  // deadlines: offers you did not take, and orders you did not deliver
  O.offers = O.offers.filter(o => o.offerUntil > S.t);
  for (const o of O.active.slice()) if (o.due <= S.t){ O.active.splice(O.active.indexOf(o), 1); const c = CUSTOMERS.find(x => x.id === o.cust);
    O.done.unshift({...o, t:S.t, ok:false}); O.done = O.done.slice(0, 20);
    log('Oppdraget for ' + c.no + ' ble ikke levert i tide: ' + fmt(o.left, 0) + ' av ' + fmt(o.kg, 0) + ' kg ' + SPECIES[o.sp].no.toLowerCase() + ' mangler.', 'The order for ' + c.no + ' was not delivered in time: ' + fmt(o.left, 0) + ' of ' + fmt(o.kg, 0) + ' kg of ' + SPECIES[o.sp].en.toLowerCase() + ' missing.');
    S.rep[o.cust] = clamp(repOf(o.cust) - 10, 0, 100); msg(c.no, 'Bestillingen på ' + fmt(o.kg, 0) + ' kg ' + SPECIES[o.sp].no.toLowerCase() + ' kom ikke i tide. Vi får ta det neste gang.', 'The order for ' + fmt(o.kg, 0) + ' kg of ' + SPECIES[o.sp].en.toLowerCase() + ' did not arrive in time. Maybe next time.'); }
  // new offers in the morning: one or two a day, at most three open
  if (gDate(H).getUTCHours() !== 6 || O.offers.length >= 3) return;
  const n = 1 + (h2(Math.floor(H / 24), 1301) < 0.4 ? 1 : 0);
  for (let k = 0; k < n && O.offers.length < 3; k++){
    const pool = CUSTOMERS.filter(custNear).map(c => ({c, w:(0.5 + repOf(c.id) / 100) * (custSp(c).some(sp => spCatchable(sp, H)) ? 1 : 0)})).filter(x => x.w > 0); if (!pool.length) return;
    let r = Math.random() * pool.reduce((a, x) => a + x.w, 0), c = pool[0].c; for (const x of pool){ r -= x.w; if (r <= 0){ c = x.c; break; } }
    const sps = custSp(c).filter(sp => spCatchable(sp, H) && turRoom(sp, H) > 150); if (!sps.length) continue;   // within the access and the quotas (09g-turer.js)
    const sp = sps[Math.floor(Math.random() * sps.length)], cap = capHold();
    let kg = c.big ? Math.round(clamp(cap * (0.4 + Math.random() * 0.5), 100, 800) / 10) * 10 : Math.round((20 + Math.random() * 60) / 5) * 5;
    if (sp === 'kveite') kg = 20 + Math.round(Math.random() * 3) * 10;
    if (sp === 'blakveite') kg = Math.round(clamp(cap * (0.6 + Math.random() * 0.6), 300, 3000) / 50) * 50;   // a set or two on the edge
    kg = Math.max(10, Math.min(kg, Math.round(turRoom(sp, H) * 0.8 / 10) * 10));
    const rf = 0.8 + repOf(c.id) / 250, prem = Math.round((c.big ? 0.1 + Math.random() * 0.1 : 0.2 + Math.random() * 0.2) * rf * 100) / 100;
    O.offers.push({id:++O.seq, cust:c.id, port:c.port, sp, kg, left:kg, q:c.q, prem, bonus:Math.round((c.big ? 1500 + Math.random() * 1500 : 1000 + Math.random() * 1000) * rf / 100) * 100, offerUntil:S.t + 1440, days:sp === 'blakveite' ? 4 : c.big ? 3 : 2});
  }
}
