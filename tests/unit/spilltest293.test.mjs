// Regressions from the December playtest. Keep the browser-only sale and the
// actual transfer separate: the former uses the result of lottSplit verbatim.
export default function (t){
  const ui = {kr:v => Math.round(v) + ' kr', gearLogEntry:s=>({id:s.id}), coordStr:()=>'', fmt:String};
  const added = Object.keys(ui).filter(k => !(k in globalThis));
  for (const k of added) globalThis[k] = ui[k];
  try { play(t); }
  finally { for (const k of added) delete globalThis[k]; }
}
function play(t){
  const K = t.K;
  K.set('S', K.newState()); K.set('loreNewBoat', () => null); K.ensureFleet();
  const S = K.get('S'), b = S.boat, pid = 'finnsnes';
  b.type = 'sjark'; K.applyVessel(); b.status = 'port'; b.port = pid; b.pos = {...K.portById(pid).p};
  const bid = S.cur, v = K.newVesselObj('sjark', pid); v.boat.status = 'port';
  const hand = name => Object.assign(K.genCrew(), {name, off:false, bi:false, trip:1, share:1, lv:'erfaren'});
  const a = hand('Per Berg'), c = hand('Ole Hansen'); S.crew = [a,c];
  S.hold = [{sp:'torsk',kg:240,cls:K.SPECIES.torsk.ref,fresh:100,hook:true}];
  const amount = K.holdNet(), before = K.lottSplit(amount), cash = S.cash;
  const pay = (split, person) => split.per.find(p=>p.c===person)?.kr || 0;
  const first = pay(before,a);
  t.ok(first>0 && !K.crewMove(a,v.id) && cash-S.cash===first,'oppgjør ved flytting');
  t.ok(!K.withVessel(v,()=>K.crewMove(a,bid)), 'tilbake på samme kai');
  b.trip = JSON.parse(JSON.stringify(b.trip));
  const after = K.lottSplit(amount);
  t.eq(pay(after,a),0,'allerede betalt lott blir ikke utbetalt ved salg');
  t.eq(pay(after,c),pay(before,c),'den andre fiskerens lott er uendret');
  const late = hand('Kari Nilsen'); delete late.trip; S.crew.push(late);
  t.eq(pay(K.lottSplit(amount),late),0,'ny på kaia får ikke lott for gammel fangst');
  S.crew = [a,c]; a.trip = 1; b.trip.settled.added = 240; S.hold[0].kg = 480;
  const more = K.lottSplit(2*amount);
  t.eq(pay(more,a),first,'tilbake om bord får Per lott bare på den nye halvparten');
  t.near(pay(more,c),pay(before,c)*2,1,'Ole får lott av begge fangstene');
  S.crew = []; S.hold = []; b.trip = null;
  S.ach = null; S.gearLog = [{kind:'line',tHaul:null},{kind:'teine',tHaul:123}]; K.achSeed();
  t.ok(!S.ach.c.haul,'gammel lagring med line i sjøen og trukne teiner gir ikke trekkmerket');
  S.ach = null; S.gearLog[0].tHaul = 144; K.achSeed();
  t.ok(!!S.ach.c.haul,'gammel lagring med trukket line gir trekkmerket');
  const pg = S.pgear = K.newPGear(); S.ach = null; K.achState();
  pg.lines.hyse.n = pg.lines.hyse.baited = 0; pg.lines.hyse.bt = {};
  const abort = (s,done=0) => {
    b.gop = {op:'set', s, n:s.n, done, a:b.pos, b:b.pos, hooksPer:600};
    K.gopAbort('stop');
  };
  const line = () => ({kind:'line',lk:'hyse',n:4,baitW:{makrell:4},cond:1});
  const cost = K.BAITS.makrell.kr*K.LINE_KINDS.hyse.baitKg;
  K.tripOf().baitKr = cost*4+40;
  abort(line());
  t.eq(K.tripOf().baitKr,40,'ubrukte stamper gir ingen ekstra agnutgift');
  t.eq(S.ach.c.haul||0,0,'stopp før setting gir ikke trekkmerket');
  const pot = {kind:'teine',pot:'big',n:4,bait:'makrell'}, kg=4*(K.POTS.big.bait||K.GPRICE.potBait);
  K.tripOf().baitKr = kg*K.BAITS.makrell.kr; K.tripOf().potBait = kg;
  abort(pot);
  t.eq([K.tripOf().baitKr,K.tripOf().potBait],[0,0],'teineagn tilbake i både kostnad og vekt');
  const partial = line(); K.tripOf().baitKr = cost*4; K.gearUnset(partial,3);
  t.eq(K.tripOf().baitKr,cost,'ett av fire gir bare én stamp i felleskostnaden');
  // Keep the bottom and the line fixed, only the direction changes.
  const q = K.P(69.4,17.2);
  S.t = (Date.UTC(2028,2,6,12)-K.EPOCH)/60000;
  K.set('depthF',()=>55); K.set('legClear',()=>true); K.set('isLand',()=>false);
  K.set('ruBlockMsg',()=>null); K.set('fjordLimits',p=>p.x>q.x+0.2 ? {hooks:5000,nets:80}:null);
  S.crew = [c]; b.status='idle'; b.port=null; b.pos={...q}; b.rig='garn'; pg.kits.n=6;
  pg.nets = [{id:'gn',mesh:180,ty:'bunn',n:4,cond:0.91,max:0.87}];
  t.eq(K.startSet('garn',{nid:'gn'},0,0),null,'kan sette bøtte garn');
  K.gopAbort('stop');
  t.eq(pg.nets[0].max,0.87,'bøtegrensen er den samme etter stopp');
  b.rig='line'; b.status='idle'; pg.lines.hyse.n=pg.lines.hyse.baited=18; pg.lines.hyse.bt={makrell:18};
  const trySet = n=>K.startSet('line',{lk:'hyse',n},0,Math.PI/2);
  t.ok(!!trySet(9),'starter utenfor, midtpunkt innenfor, ni stamper skal avvises');
  if (b.gop) K.gopAbort('stop');
  b.status='idle'; t.eq(trySet(8),null,'åtte stamper får plass');
  K.finishSet(b.gop,S.t/60);
  S.sets=[]; b.status='idle'; b.pos={x:q.x+1,y:q.y};
  t.ok(!!trySet(1),'opptatte kroker teller også resten av døgnet');
  if (b.gop) K.gopAbort('stop');
  S.pgear = K.newPGear();
  t.eq(K.fjordUse([], S.t/60).hooks,0,'ny redskapsbeholdning fra en ny start har ikke brukt kroker');
  S.pgear = pg;
  b.status='idle'; S.t+=1440;
  t.eq(trySet(1),null,'etter midnatt er det plass igjen');
  K.gopAbort('stop');
  const s = {id:'avbrutt', kind:'line'};
  S.gearLog = [{id:s.id}]; b.trip = null;
  K.haulRecord({kg:21.27,done:1},s,false);
  K.haulRecord({kg:88.49,n:3},s,true);
  t.eq(S.gearLog[0].kg,110,'avrunder bare samlet vekt i loggen');
  t.eq(Math.round(b.trip?.g?.kg || 0),110,'hele vekten med i turoppsummeringen');
  // Expenses belong to the boat on the posting, even when a second boat
  // bunkers during the same plan day, or the first day opens at zero.
  S.ops = K.plan2New({on:true}); S.stats.costs=0;
  const o=S.ops, r=o.run={day:{steps:[]},t0:S.t/60,cost0:0};
  v.ops = K.plan2New({on:true});
  const r2 = v.ops.run = {day:{steps:[]},t0:r.t0,cost0:0};
  K.book('diesel',-340,'Diesel','Fuel');
  K.plan2CostDay(o,r);
  t.eq(o.stats.sum.cost,340,'første utgift etter null');
  o.stats.sum.cost=0; o.stats.days=[]; r.cost0=S.stats.costs;
  K.book('diesel',-1482,'Diesel','Fuel',v.id); K.book('agn',-720,'Agn','Bait');
  K.plan2CostDay(o,r);
  t.eq(o.stats.sum.cost,720,'den andre båtens diesel er ikke med');
  K.plan2CostDay(v.ops,r2);
  t.eq(v.ops.stats.sum.cost,1482,'to aktive planer får bare sine egne utgifter');
  o.on=false;
  K.book('diesel',-200,'Diesel','Fuel');
  t.eq(o.stats.sum.cost,720,'pause beholder tidligere utgifter og tar ikke med nye');
  o.on=true;
  const place = {...b.pos,k:'felt',n:5,soak:8,lk:'hyse',hdg:0};
  o.places = [5,5,4,4].map((n,i)=>({...place,id:'q'+i,n})); o.home=pid; o.M=pid; o.rig='line'; o.jig=false; o.land.when='trip';
  const st=K.plan2State(o); st.at={p:b.pos,port:null}; st.sets=[]; st.hold=0; st.me.energy=100;
  st.aboard.line.n=st.aboard.line.baited=st.aboard.line.kinds.hyse.n=st.aboard.line.kinds.hyse.baited=18;
  const day=K.planDay(o,r.t0,st);
  t.eq(day.steps.filter(s=>s.k==='sett').map(s=>s.n),[5,3],'kun åtte stamper i fjorden');
  t.eq(day.steps.filter(s=>s.k==='trekk').map(s=>s.n),[5,3],'ingen tomme trekk');
  const tired = {...st,at:{p:b.pos,port:pid},me:{...st.me,aboard:true,energy:25}};
  const restedDay = K.planDay(o,r.t0,tired);
  t.ok(restedDay.steps.some(step=>step.k==='trekk') && restedDay.home > r.t0+8,'ved kai må energikravet dekke dagens trekk, ikke bare setting');
  o.places.length=1;
  st.sets=[{...place,fid:'q0',kind:'line',tSet:S.t-720}];
  const overdue=K.planDay(o,r.t0,st);
  t.ok(overdue.steps.some(x=>x.k==='trekk') && overdue.steps.some(x=>x.k==='lever'),'trekk ved ankomst utløser levering');

  // An early haul frees the prior day's hooks, not today's allowance.
  const field = {...place,n:8,soak:6}, old = {...field,kind:'line',fid:'old',hooks:4800,tSet:S.t-1440};
  const fields = [{...field,id:'old'},{...field,id:'next'}];
  const alternate = {...o,places:fields,dep:K.driftHod(r.t0)};
  const occupied = {...st,sets:[old]};
  const setsFor = (plan,state) => K.planDay(plan,r.t0,state).steps.filter(x=>x.k==='sett').map(x=>x.n);
  t.eq(setsFor(alternate,occupied),[8],'gårsdagens line trekkes før åtte nye stamper settes på neste felt');
  t.eq(setsFor({...alternate,places:fields.slice().reverse()},occupied),[],'ingen ledig plass før det gamle feltet er trukket');
  t.eq(setsFor(alternate,{...st,sets:[{...old,tSet:S.t-60}]}),[],'stående line opptar fortsatt plass når neste felt besøkes før trekk');
  t.eq(occupied.sets.length,1,'planlegging endrer ikke redskap i sjøen');
  S.equip.linehaler = true;
  t.ok(K.plan2Check(alternate,occupied).ok,'testbåten har gyldig plan og linehaler');
  const warns = () => K.plan2Check(alternate,occupied).warnings.some(w=>/fjord/i.test(w));
  t.ok(!warns(),'forhåndsvisningen teller ikke gårsdagens trukne line');
  pg.fjordDay={day:K.hookDay(r.t0),hooks:3000};
  t.eq(setsFor(alternate,occupied),[3],'dagens 3000 kroker teller selv når gårsdagens 4800 er tatt opp');
  t.ok(warns(),'forhåndsvisningen varsler om reell begrensning etter trekking');
  pg.fjordDay.hooks=4800;
  t.eq(setsFor(alternate,{...st,sets:[{...old,tSet:S.t-420}]}),[],'dagens line frigjør ikke døgnkvoten ved trekk');
  delete pg.fjordDay;
  const later = {...field,soak:2,id:'old'};
  t.eq(setsFor({...o,places:[later]},{...st,sets:[{...old,tSet:S.t-60}]}),[8],'omsetting etter venting frigjør gammel line før ny reservasjon');

  // Eight hauled, five baited left aboard: the five go out again the same day (a full string was asked for, so none did, with no word why).
  const few = {...st,sets:[{...old,tSet:S.t-60}],aboard:{...st.aboard,line:{...st.aboard.line,n:5,baited:5,kinds:undefined}}};
  t.eq(K.plan2Ready('line',few,'hyse'),5,'fem egnede stamper om bord');
  t.eq(setsFor({...o,places:[later]},few),[5],'fem egnede stamper settes igjen samme dag etter et trekk på åtte');

  const nets = {...occupied,sets:[{...old,kind:'garn',ty:'bunn',n:80}],aboard:{...st.aboard,garn:80}};
  const netPlan = {...alternate,rig:'garn',places:fields.map(q=>({...q,n:80,soak:24}))};
  t.eq(setsFor(netPlan,nets),[80],'trekk av 80 garn frigjør plass til 80 på neste felt');

  // The limit is 80 cod nets; a monkfish string is not counted, whatever other nets are aboard. The plan has to look at the string
  // that goes out (cycleSpec), not at everything aboard.
  const were0 = pg.nets, str = (ty,n) => ({id:ty+n,mesh:ty === 'bunn' ? 156 : 360,ty,n,cond:1,max:0.95});
  // (the fields lie north of 62° N in March, when no nets for monkfish may be set, § 39: the plan leaves them aboard then (plansesong.test.mjs).
  // Here it is the 80 that is asked about, with the water's rules off as above, so the season is open)
  const brf0 = K.get('brfClosed'); t.eq(K.brfClosed(fields[0], r.t0), true, 'feltene ligger der breiflabbgarn er stengt i mars'); K.set('brfClosed',()=>false);
  const netSets = (list,ns) => { pg.nets = list; const sum = list.reduce((a,l)=>a+l.n,0);
    return setsFor({...netPlan,places:ns.map((n,i)=>({...field,id:'g'+i,n,soak:24}))},{...st,sets:[],aboard:{...st.aboard,garn:sum}}); };
  t.eq(netSets([str('breiflabb',100),str('bunn',1)],[100]),[100],'100 breiflabbgarn settes selv om det ligger ett torskegarn om bord');
  t.eq(netSets([str('bunn',100),str('breiflabb',1)],[100]),[80],'100 torskegarn stopper på 80 selv om det ligger ett breiflabbgarn om bord');
  t.eq(netSets([str('breiflabb',100),str('bunn',100)],[100,100]),[100,80],'først breiflabbgarn uten grense, så torskegarn til grensen');
  t.eq(netSets([str('breiflabb',60),str('bunn',50),str('bunn',50)],[50,60,50]),[50,60,30],'to torskelenker deler grensen, breiflabblenka mellom dem teller ikke');
  t.eq(pg.nets.map(l=>l.n),[60,50,50],'planleggingen deler ingen lenke');
  t.eq(netSets([str('bunn',100),str('breiflabb',90),str('bunn',70)],[100,70]),[80,70],'80 av et ønske om 100 tas av breiflabblenka, som settingen gjør, og bruker ikke av grensen');
  K.set('brfClosed',brf0);
  t.eq(netSets([str('breiflabb',100),str('bunn',100)],[100]),[80],'og når det er stengt, går torskegarnene ut i stedet, opp til grensen');
  pg.nets = were0;

  // Full during the first haul, with another one still scheduled. The
  // stored fairway has to survive, even with no new route search.
  const last = {...place,act:{fid:'q0'}}, next = {...place,act:{fid:'q1'}};
  S.plan = {ops:true,p2:{},idx:1,wps:[last,next,{port:pid}],unsafe:[]};
  r.trip={to:1,anchor:true}; r.day.steps=[{k:'trekk'},{k:'hjem'}];
  K.set('groundCheck',()=>false); K.set('drLeg',()=>({w:[[500,700]]}));
  K.planFullHold();
  t.eq(S.plan.wps.slice(1).map(w=>w.port||[w.x,w.y]),[[500,700],pid],'full båt følger lagret farlei til mottaket uten flere trekk');
  t.eq(r.day.steps.map(s=>s.k),['trekk','lever','hjem'],'levering før hjemtur ved full last');

  // The same with the jig: its stop has hours and no act, and the plan has no gear at all.
  const spot = {...place,id:'j0',k:'juks'}, jigO = {...o,places:[spot],rig:'none',jig:true}, were = S.ops;
  S.ops = jigO; S.ops.run = {trip:{to:1,anchor:true},day:{steps:[{k:'juks',pid:'j0'},{k:'hjem'}]}}; S.ops.on = true;
  S.plan = {ops:true,p2:{},idx:1,wps:[{x:spot.x,y:spot.y,port:null,fish:3},{x:499,y:701,port:null,fish:0,leia:true},{port:'heim'}],unsafe:[]};
  K.planFullHold();
  t.eq(S.plan.wps.slice(1).map(w=>w.port||[w.x,w.y]),[[500,700],pid],'full båt med juks følger farleia til mottaket, ikke hjem');
  t.eq(S.ops.run.day.steps.map(s=>s.k),['juks','lever','hjem'],'juks: levering før hjemtur ved full last');
  S.ops = were;

  // The whole line ends outside the fjord, the interrupted line inside.
  S.plan=null; b.status='idle'; b.pos={x:q.x+4.45,y:q.y}; S.sets=[]; pg.kits.n=6;
  pg.lines.hyse.n=pg.lines.hyse.baited=10; pg.lines.hyse.bt={makrell:10};
  K.tripOf().baitKr=0;
  t.eq(K.startSet('line',{lk:'hyse',n:10},0,-Math.PI/2),null,'hel line har midtpunkt utenfor fjorden');
  b.gop.done=9; K.gopAbort('stop');
  t.eq(S.sets[0]?.hooks,4800,'avkortet line med midtpunkt innenfor holder grensen');
  t.eq([pg.lines.hyse.n,pg.lines.hyse.baited,K.tripOf().baitKr],[2,2,8*cost],'for mye satt kommer tilbake med agn og kostnad');
}
