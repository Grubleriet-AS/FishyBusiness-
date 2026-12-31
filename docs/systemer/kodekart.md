# Kodekart

Seksjonene og funksjonene i hver kildefil, med linjenummer, i rekkefølgen malen setter dem sammen i (`src/index.html`). Lages av `python3 tools/docs/kodekart.py` og skrives på nytt av `/lever`, så linjenumrene kan være litt gamle; navnene og rekkefølgen stemmer. Slå opp her og bruk `grep` i stedet for å lese en stor fil hel.

## `src/js/errtrap.js` (179 linjer)

THE ERROR TRAP (02.11.2026; Jonas: «det viktigste er at vi klarer å fange opp så mange feil automatisk som mulig slik at vi

- **1** THE ERROR TRAP (02.11.2026; Jonas: «det viktigste er at vi klarer å fange opp så mange feil automatisk som mulig slik at vi
- **18** THE TRACE (steg 139, DIAG1, 18.11.2026; Jonas: «den sirkulære loggbufferen skal fange opp de siste 8–10 abstrakte

## `src/js/core/00-proj.js` (65 linjer)

- **2** CORE START
- **4** PROJECTION: UTM zone 33 (ETRS89, EPSG:25833)
  - 30 `utm33(lat, lon)`
  - 45 `utm33inv(E, N)`
  - 60 `natP(lat, lon)`
  - 61 `natLL(p)`

## `src/js/core/00b-game-site.js` (40 linjer)

THE GAME'S TWO NAMES AND ADDRESSES (steg 233, docs/planer/the-cold-blue.md)

- **1** THE GAME'S TWO NAMES AND ADDRESSES (steg 233, docs/planer/the-cold-blue.md)
  - 7 `gameLangOf(host, search)`
  - 17 `gameUrlOf(proto, host, lang)`
  - 29 `hbWebUrl(id, lang, host)`

## `src/js/core/01-world.js` (714 linjer)

THE COAST'S DATA (VK2, steg 341, 29.12.2026, docs/planer/verden.md)

- **1** THE COAST'S DATA (VK2, steg 341, 29.12.2026, docs/planer/verden.md)
  - 42 `onCoast(f)`
  - 43 `coastStart(coast, frame)`
  - 70 `calMigrate(o)`
- **116** one clock for everyone (05.10.2026, the shared world V1)
  - 164 `gridScale(p)`
  - 168 `gridGamma(p)`
  - 186 `farL(kind, p)`
  - 194 `expoFar(p)`
  - 199 `landFracM(x, z)`
  - 204 `landXIn(X, x, z)`
  - 209 `dcCellFar(p)`
  - 216 `b64bytes(s)`
  - 217 `varints(b)`
  - 226 `loadFine()`
  - 235 `loadRoads()`
  - 252 `inHarbour(p)`
  - 259 `legHazard(a, c, sd)`
  - 272 `legHazardMemo(a, c, sd)`
  - 277 `draftHazards()`
  - 294 `legReady(a, c)`
- **303** THE NAMES OF THE FISHING GROUNDS IN THE TEXTS (Ø14 F3 of docs/planer/fangstfelt.md, 11.11.2026)
  - 323 `feltNameAt(p, lim = 1.5 * NM)`
  - 336 `placeAt(p)`
  - 345 `feltNear(p, R)`
  - 356 `feltLawful(sp, p, H)`
  - 359 `nearestPlace(p)`
  - 365 `groundCheck(a, c, sq = 0)`
  - 406 `runAground(p)`
  - 435 `rocksNear(a, b, r)`
  - 445 `rocksIn(x0, y0, x1, y1)`
  - 453 `rocksAlong(a, b, r)`
  - 467 `coastDist(p)`
  - 468 `coastDistFar(p)`
  - 474 `decodeContours()`
  - 483 `isLand(p)`
  - 489 `landNat0(p)`
  - 496 `isLandHarbour(p)`
  - 501 `isLandFar(p)`
  - 507 `isLandUI(p)`
  - 513 `inHarbourPocket(p)`
  - 519 `harbourNear(x, z)`
  - 525 `qPockets()`
  - 526 `pocketHit(US, QS, x, z)`
  - 533 `pocketsIn(x0, y0, x1, y1)`
  - 542 `legClear(a, b)`
  - 556 `legClearMemo(a, b)`
  - 589 `portLabel(p)`
- **605** the harbour unit (02.10.2026)
  - 640 `unitLong(U)`
  - 645 `unitAlong(U, kind, L)`
  - 658 `fillOut(U, lx, lz)`
  - 671 `onUnitGround(p)`
  - 681 `unitCovers(x, z, m)`
  - 689 `bridgeUnderUnit(br, extra)`
  - 694 `portApproach(pt)`

## `src/js/core/01b-mapdata.js` (492 linjer)

MAP DATA (phase K3 of the coast plan): the rasters in 10 km blocks, fetched in packs from map/

- **1** MAP DATA (phase K3 of the coast plan): the rasters in 10 km blocks, fetched in packs from map/
  - 31 `mapOnReady(f)`
- **32** IndexedDB, by content
  - 33 `mapIdb()`
  - 37 `idbDo(mode, f)`
  - 38 `mapFetch(pk)`
  - 75 `mapStale(pk)`
- **85** the manifest and the packs
  - 89 `mapStart(base)`
  - 117 `mapLoad(pk)`
  - 128 `mapPackOf(L, bx, by)`
  - 129 `mapPacksIn(kind, x0, y0, x1, y1)`
  - 140 `mapSimPacks(p, r)`
  - 141 `mapReadyAt(p, r)`
  - 143 `mapSimAt(p)`
  - 144 `mapViewAt(p)`
  - 147 `mapKindIn(kind, p, memo)`
  - 150 `mapNeed(p, r)`
  - 156 `mapPreload(pts, kinds, onProgress)`
  - 173 `mapLoadKind(kind)`
- **174** blocks
  - 175 `med16(raw, n)`
  - 181 `med8(raw, n)`
  - 186 `mapDecode(L, raw)`
  - 201 `mapBlock(L, bx, by)`
  - 216 `mapBlockWarm(L, bx, by)`
  - 235 `mapDecodeOff(L, raw)`
  - 246 `mapHasBlock(L, bx, by)`
  - 249 `mapBlockKnown(L, bx, by)`
  - 252 `rcell(L, ix, iy)`
  - 260 `rbil(L, p)`
  - 265 `rbilM(L, x, z)`
- **269** the fine ground along the sea (Ø13 K1, 11.11.2026)
  - 277 `finBlock(L, bx, by)`
  - 283 `finCell(L, ix, iy)`
  - 299 `finH(x, z, h)`
- **311** the detail map from the terrain model (DTM D2, steg 186, 02.12.2026)
  - 317 `dtmBlock(bx, by)`
  - 323 `dtmAt(x, z)`
  - 330 `mapHasM(L, x0, z0, x1, z1)`
  - 337 `mapVec(pk, name)`
  - 345 `mapViewReady(x0, y0, x1, y1, then, kinds)`
  - 352 `simAreaReady()`
- **363** THE CHART'S OWN DEPTHS ROUND THE HARBOURS (DY2, steg 288, 23.12.2026; docs/planer/dybde-naer-land.md)
  - 379 `sjoOpenHere()`
  - 382 `sjoFile(pk)`
  - 387 `sjoIn(x0, y0, x1, y1)`
  - 393 `sjoReady(pk)`
  - 394 `sjoEnsure(pk)`
  - 401 `sjoWin(pk)`
  - 410 `sjoPrep(v, q, nx, nz)`
  - 431 `sjoRead(W, x, z, o)`
  - 442 `sjoMix(o, d)`
  - 445 `sjoAt(x, z)`
  - 453 `depthFineM(x, z)`
  - 454 `depthFine(p)`
  - 458 `harbDeep(p)`
  - 462 `sjoVer(x0, z0, x1, z1)`
  - 464 `sjoCut(x0, z0, x1, z1)`
  - 477 `sjoCells(w, L)`
  - 487 `mapDrop(pk)`

## `src/js/core/01c-vec.js` (228 linjer)

THE COAST'S VECTORS (part 4 of the coast-wide plan, 03.10.2026): buildings, roads, bridges, piers and quay faces

- **1** THE COAST'S VECTORS (part 4 of the coast-wide plan, 03.10.2026): buildings, roads, bridges, piers and quay faces
  - 25 `inQuad(Q, x, z)`
  - 30 `pierBoxes(out, kind, n, X, Z, src)`
  - 47 `vecDecode(D)`
  - 126 `flyteTile(tx, ty)`
  - 135 `vecFinish(r)`
  - 145 `vecWorker()`
  - 162 `vecInput(pk, inflate)`
  - 170 `vecDecodeHere(pk)`
  - 172 `vecTile(tx, ty)`
  - 181 `vecTilesIn(x0, z0, x1, z1)`
  - 189 `roadsIn(x0, z0, x1, z1)`
  - 202 `bridgesIn(x0, z0, x1, z1)`
  - 204 `vecWant(x0, y0, x1, y1, then)`
  - 212 `vecPrune(pts, R = 60)`

## `src/js/core/01d-coast.js` (148 linjer)

THE COAST AS THE TRUTH FOR LAND AND SEA (04.10.2026; the user: «Jeg vil ha bort det som er i magenta», the land is to follow

- **1** THE COAST AS THE TRUTH FOR LAND AND SEA (04.10.2026; the user: «Jeg vil ha bort det som er i magenta», the land is to follow
  - 15 `coastBuild(b, T, CC, COX, COY)`
  - 51 `coastQuery(I, x, y)`
  - 68 `coastDistQ(I, x, y, cap)`
  - 83 `coastIndexAt(p, ask = true)`
  - 93 `coastSegHit(a, b)`
  - 118 `coastAt(p)`
  - 120 `coastAtIf(p)`
  - 122 `coastSdIf(p, cap)`
  - 124 `coastDistM(p, cap)`
  - 126 `coastWorker()`
  - 136 `coastDone(pk, r)`
  - 137 `coastBuildHere(pk)`
  - 138 `coastEnsure(pk)`

## `src/js/core/01e-marks.js` (154 linjer)

THE SEA MARKS ALONG THE WHOLE COAST (05.10.2026; Jonas: «Sjømerker må ordnes langs hele kysten. Alt senja har, må resten av

- **1** THE SEA MARKS ALONG THE WHOLE COAST (05.10.2026; Jonas: «Sjømerker må ordnes langs hele kysten. Alt senja har, må resten av
  - 11 `marksAdd(pk)`
  - 27 `marksSenja(list, lights)`
  - 44 `marksRocksIn(x0, y0, x1, y1)`
  - 49 `marksNear(kind, x, y, R)`
  - 67 `markSvg(mk, u)`
- **87** THE NAMES OF THE FISHING GROUNDS ALONG THE WHOLE COAST (B2 of docs/planer/bestand-og-flaate.md, 01.11.2026)
  - 106 `feltData()`
  - 120 `feltIn(x0, y0, x1, y1, all)`
  - 129 `feltShapesFrom(bytes)`
  - 142 `feltShape(f)`

## `src/js/core/01f-land.js` (94 linjer)

THE COAST'S LAW (VK3, steg 343, 31.12.2026, docs/planer/verden.md)

- **1** THE COAST'S LAW (VK3, steg 343, 31.12.2026, docs/planer/verden.md)
  - 48 `regelverk(land, bok)`
  - 55 `rbVelg()`
- **73** which coast a boat and a harbour belong to (VK4, steg 345, 31.12.2026)
  - 85 `kystMerk(v)`
  - 86 `kystHavner()`
  - 89 `saveFremmed(o)`

## `src/js/core/02-species-gear.js` (713 linjer)

Placeholder prices (NOK/kg, grade A) – to be tuned

- **203** the minimum sizes (steg 59, 10.11.2026; Jonas 07.11.2026, valg 3 A: «etter § 47 med sonene»). Høstingsforskriften § 47 as read
  - 216 `lwKg(sp, cm)`
  - 220 `minZone(p)`
  - 223 `min47Cm(sp, p)`
  - 224 `minCmNo(sp, p)`
  - 241 `hummerOpen(p, H)`
  - 242 `lepOpen(p, H)`
  - 243 `lepWhen(p, H)`
  - 244 `hummerOpenNo(p, H)`
  - 263 `lepOpenNo(p, H)`
  - 266 `lepWhenNo(p, H)`
  - 272 `lepMix(p)`
  - 275 `lepDraw(p)`
  - 278 `minKgAt(sp, p)`
  - 279 `minKgNo(sp, p)`
  - 283 `letGo(sp, w, p, H)`
  - 284 `letGoNo(sp, w, p, H)`
  - 307 `relLive(sp, kg, how, H)`
  - 320 `relNote(sp, kg)`
- **326** vessels, equipment, crew
- **402** three boats made for certain species (steg 272, 22.12.2026, Jonas: «vi kan sannsynligvis lage båter som er mer spisset inn mot
  - 524 `fuelWeek(w)`
  - 526 `fuelPrice(H = S.t / 60, pid = S.boat && S.boat.port, diesel = BOAT.die…)`
  - 624 `equipFits(k, type)`
- **625** the upgrades in tiers (OPP1 of docs/planer/oppgraderinger.md, 07.11.2026)
  - 629 `upgSum(...p)`
  - 634 `equipLv(k, eq = S.equip, type = S.boat && S.boat.type)`
  - 638 `equipTier(k, eq, type)`
  - 642 `tierUnits(k, lv, type = S.boat && S.boat.type, eq = S.equip)`
  - 648 `tierKr(k, lv, type = S.boat && S.boat.type, eq = S.equip)`
  - 653 `equipKr(k, eq = S.equip, type = S.boat && S.boat.type)`
  - 659 `knifeX(eq, type)`
  - 660 `hookX(f, eq, type)`
  - 663 `jigSlip(eq, type)`
  - 666 `fuelBase(v, vmax, planing)`
  - 667 `fuelKOf(V)`
  - 669 `vesselDerive(V)`
  - 682 `reqOf(V)`
  - 688 `reqFill(eq, type)`
  - 706 `lsaOf(V)`

## `src/js/core/03-simulation.js` (1781 linjer)

fleet: each vessel keeps its own state; the company holds the rest. The simulation steps through the vessels one at a

- **1** fleet: each vessel keeps its own state; the company holds the rest. The simulation steps through the vessels one at a
  - 4 `curVessel()`
  - 5 `storeVessel(v)`
  - 6 `bindVessel(v)`
  - 7 `ensureFleet()`
  - 8 `withVessel(v, fn)`
  - 11 `onVessel(v, fn)`
  - 16 `eachVessel(fn)`
  - 18 `vget(v, k)`
  - 19 `vesselById(id)`
- **20** fleet rules (deltakerforskriften, J-30-2026): the company can have one vessel in the open group, and none there if it owns a
  - 22 `openVesselId()`
  - 24 `wpStop(w)`
  - 25 `meAboard()`
  - 28 `noCrewText()`
  - 33 `access()`
  - 34 `accessNo()`
  - 36 `vesselValue(v)`
  - 43 `vesselSeq()`
  - 52 `vesselGone(v)`
  - 57 `newVesselObj(type, pid, lic)`
- **69** the yard's rebuilds, per boat (S.boat; the user's list 04.10.2026): a bigger hold in three steps, the last doubling it (more
  - 98 `speedSum(b, V, T)`
  - 160 `trimRescale(v0)`
  - 168 `trimFleet(change)`
  - 175 `trimSet(k)`
- **180** a bought boost given again to a save that went on without it (HS3, 11.11.2026, docs/planer/haill-saldo.md; ui/10i-shop.js shopBack)
  - 184 `backT(doneMs, nowMs, t, world)`
  - 192 `boostBack(on, list, stack)`
  - 206 `trimBack(c)`
  - 214 `givenKeep(ids, at, now, days)`
  - 221 `trimWords(k, how)`
  - 230 `trimEnd(at)`
  - 232 `powerX(b)`
  - 236 `applyVessel()`
  - 264 `speedPin()`
  - 278 `jigPer(eq, type)`
  - 279 `effortOf(people, jk, hand, per = jigPer()`
  - 280 `fishEffort()`
  - 291 `jigMeShare()`
  - 299 `jigMeCan()`
  - 306 `hash(n)`
  - 307 `h2(a, b)`
  - 308 `vn(t, s)`
  - 309 `sstep(a, b, x)`
  - 310 `seasonal(arr, H)`
  - 330 `wxTrack()`
  - 341 `wxMeasure(p)`
  - 351 `wxPlace(p)`
  - 359 `wxLowShape(k, m)`
  - 366 `stormsNear(H, p)`
  - 378 `wxWindF(H, p)`
  - 379 `windAt(H, p)`
  - 389 `windDir(H, p)`
  - 400 `exposure(p)`
  - 402 `fcErr(H, now, seed)`
  - 403 `fcWind(H, now, p)`
  - 405 `beaufort(W)`
  - 419 `climW(p)`
  - 426 `climV(key, H, p)`
  - 427 `climDiff(key, H, p)`
  - 428 `climRatio(key, H, p)`
  - 429 `airTemp(H, p)`
  - 431 `precipAt(H, p)`
  - 432 `cloudAt(H, p)`
  - 433 `visibility(H, p)`
  - 435 `seaTemp(H, p)`
- **436** snow and the seasons on land (V2 and V3 of the weather plan; Jonas 09.10.2026: «vi må bygge ferdig værsystemene og årstidene»).
  - 448 `wxDay(d, p)`
  - 455 `seasonAt(H, p)`
  - 482 `snowLineAt(H, p)`
  - 489 `snowAt(H, z, p)`
  - 496 `obsAt(p)`
  - 497 `eqToHor(ra, dec, d, ob)`
  - 503 `sunEq(d)`
  - 507 `moonEq(d)`
  - 512 `sunAt(H, p)`
  - 513 `moonAt(H, p)`
  - 520 `moonName(mo)`
  - 522 `sunTimes(H, p)`
  - 533 `flagUp(H, p)`
- **539** tide: harmonic prediction per place (phase K10 of the coast plan)
  - 552 `tidePlace(p)`
  - 561 `tideH(H, p)`
  - 569 `tideEvents(H0, hours, p)`
  - 577 `auroraAt(H, p)`
  - 580 `riskLevel(W, hs)`
  - 584 `riskHere(W, hs)`
- **587** weight (the user's list 04.10.2026: «mer last og vekt betyr mindre fart ... viktig at ikke dette blir urealistisk»): what she
  - 592 `boatTons()`
  - 593 `boatTons0()`
  - 594 `loadF()`
- **595** fouling: weed and barnacles on the hull (S.boat.foul, 0 to 1) slow her up to 15 % and cost up to 25 % more fuel; it grows in
  - 599 `foulHour(H)`
  - 603 `fuelUse(b, l)`
  - 604 `fuelAdd(b, l, kr0)`
  - 608 `boatWith(o, v)`
  - 616 `trimVmax(k)`
  - 620 `fuelLph(v, W)`
  - 621 `speedCap(hs, cb = 1)`
  - 624 `noise2(x, y, s)`
  - 630 `slopeAt(p)`
  - 638 `hotField(sp, p, H, k)`
  - 644 `hotspot(sp, p, H, P = 1)`
  - 653 `schField(sp, p, H, k, si, v)`
  - 657 `school(sp, p, H)`
  - 664 `schoolHeading(sp, p, H)`
  - 673 `fieldCode(p)`
  - 676 `skreiSpot(p, d = depthF(p)`
  - 680 `gauss(u1, u2)`
  - 682 `sampleFish(sp, p, H)`
  - 687 `clsOf(sp, kg)`
  - 690 `kveiteClosed(H, p)`
  - 691 `kveiteClosedNo(H)`
  - 694 `targetF(sp, H, pilk)`
  - 699 `uerOpen(H, p)`
  - 700 `uerOpenNo(H)`
  - 704 `denPlace(p)`
  - 721 `inBasin(p)`
  - 729 `harbourNote()`
  - 734 `denTime(H)`
  - 744 `denAv(sp, q, H, T)`
  - 751 `denSp(sp, q, H, T)`
  - 762 `density(sp, p, H)`
  - 772 `eggaArea(p, d, H, E)`
  - 803 `tutBonus(sp, p)`
  - 815 `stockIdx(p)`
  - 817 `stockW(p)`
  - 822 `stockFill(v)`
  - 832 `stockAt(p, sp, H)`
  - 846 `stockNear(p, sp)`
  - 858 `takeStock(p, kg, sp, npc)`
- **868** the shared world V2 (05.10.2026; ui/10h-world.js, supabase/migrations/20261006000000_world_v2.sql): one sea, one quota and one
  - 874 `wq()`
  - 875 `wshOpen(y)`
  - 876 `wshSat(pid, sp, H)`
  - 877 `wshTake(k, kg)`
  - 882 `wshLand(port, H, acc, kgSp, codQ, krSp, coQ)`
  - 891 `initStock()`
  - 900 `stkHourLayer(s, D, g)`
  - 913 `fishedDown(p, H)`
  - 917 `fishedDownAt(p, H)`
  - 927 `stockHour(H)`
  - 948 `depthFit(sp, d, k = 1)`
  - 949 `depthFloor(sp, d, k = 1)`
  - 950 `depthFactor(sp, d, k = 1)`
  - 955 `depthF(p)`
  - 961 `depthHas(p)`
  - 970 `deepAt(p)`
  - 975 `offDepth(p)`
  - 978 `tileDepth(p, d)`
  - 985 `depthWater(p)`
  - 997 `depthAt(p)`
  - 998 `depthModel(p)`
  - 999 `grade(f)`
- **1000** How the catch keeps (D3 of the operations plan, Jonas 23.10.2026, svar 15a: calibrated against the sources)
  - 1010 `keepDay(f)`
  - 1011 `keepF(day)`
  - 1014 `keepK(x, rrs)`
  - 1016 `keepHours(f, f2, k)`
  - 1018 `supplyFactor(H)`
  - 1025 `weekOfH(H)`
  - 1026 `weekDev(sp, H)`
  - 1032 `marketPrice(sp, H, fz)`
  - 1034 `clsPrice(port, sp, c, H, hook, fz)`
  - 1040 `price(port, sp, H)`
  - 1042 `avgPrice(sp, H, days)`
- **1043** quotas north of 62° N: the regulation and the year's figures are in 03d-quota.js
  - 1044 `doyH(H)`
  - 1045 `yearH(H)`
  - 1046 `quotaState()`
  - 1066 `licValue(l, H)`
- **1086** the books (Økonomi 2, Ø1, 27.10.2026, docs/planer/okonomi/02-design.md)
  - 1108 `bookMigrate()`
  - 1116 `bookAll(parts, no, en, vid)`
  - 1133 `bookResult(y)`
- **1135** the bank's accounts (Økonomi 2, Ø3, 27.10.2026; Jonas: «Automatisk skatteavsetning, rente på sparekonto, kassakreditt med
  - 1148 `bankS()`
  - 1159 `bankMove(k, kr0, no, en)`
  - 1162 `bankAfterIncome(inKr)`
  - 1170 `taxPay(kr0, no, en)`
  - 1173 `bankRelease()`
  - 1177 `bankDay(H)`
  - 1211 `taxOf(P, form, days, skj = 0, carry = 0)`
  - 1212 `taxOfNo(P, form, days, skj = 0, carry = 0)`
  - 1222 `saldoOf(v)`
  - 1231 `companyWorth()`
  - 1249 `skjOf(frac, ri = 1)`
  - 1253 `txInit(H, adv)`
  - 1255 `yearFrac(H)`
  - 1257 `txProfit(H)`
  - 1260 `txNow(H = S.t / 60)`
  - 1266 `taxOwed(H = S.t / 60)`
  - 1271 `enkAdv(H)`
  - 1277 `taxPlan(H = S.t / 60)`
  - 1290 `asBase(y)`
  - 1294 `txClose(H)`
  - 1310 `taxDayMark(H)`
  - 1316 `taxFix(H)`
  - 1333 `taxTick(H)`
  - 1371 `foundAS()`
  - 1385 `mvaCheck(total)`
  - 1395 `trekkOf(total, len)`
  - 1400 `fmInit()`
  - 1402 `fmLand(total)`
  - 1416 `saveWorth(o)`
  - 1423 `takeLoan(amount, months, k)`
  - 1427 `payDown(x)`
  - 1436 `deal(price, ti, inn, pick)`
  - 1456 `finance(x, months)`
- **1459** an admin's correction: a vessel bought by trade-in, taken back (26.11.2026, Jonas: «Gi han tilbake båten og pengene som om kjøpet
  - 1470 `undoBuyKr(to, from)`
- **1482** an admin's correction after a save was written in from outside the game (30.11.2026; Jonas, about an account that wrote
  - 1489 `resetWhy(d)`
  - 1494 `resetApply(d)`
  - 1516 `undoBuyWhy(d)`
  - 1530 `undoBuyApply(d)`
  - 1577 `lenGroup()`
  - 1578 `codLimits(H)`
  - 1583 `codOpen(H)`
  - 1584 `codLimitNow(H)`
- **1585** haill: luck from the quay. Fresh goods: full effect for two days, fading to nothing on day seven. Sold for real money only (test mode now) or won at the pub.
  - 1621 `haillBoost()`
  - 1622 `haillLeft()`
  - 1623 `haillStage()`
  - 1625 `haillF()`
  - 1626 `luck(sp)`
  - 1630 `haillCap()`
  - 1639 `haillInit()`
  - 1647 `haillFromSrv(loc, srv, wait)`
  - 1654 `srvToT(m, srvNow, t, world)`
  - 1655 `tToSrv(m, srvNow, t, world)`
  - 1658 `boostSrv(list, stack, now)`
  - 1660 `haillMirror(list, used)`
  - 1664 `haillStock(inv, srv, used)`
  - 1669 `giveHaill(type, how, id)`
  - 1674 `useHaill(type)`
  - 1688 `pubEvening(H)`
  - 1689 `pubOpen(H)`
  - 1692 `capHold()`
  - 1694 `cargoRoom()`
  - 1696 `cargoMin(kg)`
- **1697** the daily login bonus: each real calendar day you open the game adds a point to a bonus on the fish price; each day
  - 1700 `streakState()`
  - 1701 `streakPct()`
  - 1702 `streakTouch()`
- **1713** cold: effective temperature from air temperature and wind, plus wet from rain, snow and spray. Cold, wet hands fish worse;
  - 1717 `effTemp(H)`
  - 1718 `coldPen(H, hs)`
- **1725** orders from buyers and customers: species, amount, quality, deadline and a price premium; reputation builds with each buyer
  - 1740 `gradeOk(g, q)`
  - 1741 `ordState()`
  - 1744 `custNear(c)`
  - 1749 `repOf(id)`
  - 1751 `bkOrderable(H)`
  - 1753 `bkPlant(id)`
  - 1754 `custSp(c)`
  - 1755 `spCatchable(sp, H)`
  - 1757 `ordersTick(H)`

## `src/js/core/03t-tilbud.js` (53 linjer)

Romjula 2026 (Jonas 21.12.2026, docs/planer/romjul.md; steg 270): the starter pack, the Christmas edition of Sjøværspakken and the

  - 37 `julKamp(A, elapsedMs)`

## `src/js/core/03b-sea.js` (316 linjer)

SEA: fetch, wind sea, swell

- **1** SEA: fetch, wind sea, swell
  - 11 `fetchRay(x, y, dx, dy)`
  - 30 `fetchAt(p, from)`
  - 37 `fetchCell(ix, iy, k)`
  - 48 `fetchSector(p, k)`
  - 63 `fetchFine(p, from)`
  - 73 `fetchHere(p, from)`
  - 74 `fetchField(p, from)`
  - 84 `hsWMO(U)`
  - 89 `hsWind(U, F)`
  - 91 `fetchCap(U)`
  - 92 `tpWind(U, F)`
  - 96 `wdAt(H, p)`
  - 97 `weAt(H, p)`
  - 106 `swellOpen(H, p)`
  - 115 `swellFactor(p)`
  - 117 `hsParts(p, H)`
  - 123 `hsPartsAt(p, H)`
  - 127 `hsAt(p, H)`
  - 128 `hsOpen(H, p)`
  - 130 `fcHsOpen(H, now, p)`
  - 131 `hsAtFc(p, H, now)`
  - 139 `seaCode(hs)`
  - 142 `seaHere(p, H)`
- **147** waves on a current (Ø9 F8b, docs/planer/fysikk-4-sjo-og-skrog.md F8)
  - 157 `curWave(om, U)`
  - 166 `curEff(c)`
  - 172 `curAlong(C, from, g)`
  - 175 `seaCur(p, H, q)`
  - 186 `seaDirOf(rel)`
  - 194 `seaPartsNear(p, H)`
  - 196 `seaDirF(p, H, head, q0)`
- **201** The breaking sea, brottsjøen (Ø9 F7, docs/planer/fysikk-4-sjo-og-skrog.md F7; Jonas 27.10.2026 6A: «at båten skal fungere så ekte
  - 221 `brtHash(ix, iy, t, k)`
  - 228 `brottSea(p, H)`
  - 232 `brottCond(p, H)`
  - 247 `brottEvent(ix, iy, t, cond)`
  - 253 `brottMake(ix, iy, t, u, cond)`
  - 264 `brottNear(p, T, cond)`
  - 273 `brottRel(e, p, T)`
  - 279 `brottSide(e, head)`
  - 291 `brottMinute(cond)`

## `src/js/core/03c-stability.js` (334 linjer)

STABILITY: hydrostatics, the boat's motions in a sea, and what they do to the work aboard

- **1** STABILITY: hydrostatics, the boat's motions in a sea, and what they do to the work aboard
  - 11 `hullOf(type)`
- **20** Where the load stands aboard (OB15, 09.11.2026; docs/planer/om-bord.md kap. 5, S1–S3; Jonas 09.11.2026: «Jeg ønsker jo at båten
  - 46 `stabPlaces(type)`
  - 66 `stabPull(b = S.boat)`
  - 77 `stabLoad(b = S.boat)`
  - 90 `stabOf(type = S.boat.type, load = stabLoad()`
  - 124 `motionAt(p, H, head, kn, St = stabOf()`
  - 145 `windHeel(St, U, moored)`
  - 151 `stabState(M)`
  - 160 `boatHead(H, b = S.boat)`
  - 162 `motionHere(H, b = S.boat)`
  - 169 `hsWork(p, H)`
  - 173 `stabTick(H)`
- **189** THE HULL IN THE SEA: buoyancy per section (Fysikk 4 F2, 07.11.2026; docs/planer/fysikk-4-sjo-og-skrog.md, Jonas' choice 2B)
  - 199 `hullSections(type, zb, zs)`
  - 229 `secArea(H, i, h)`
  - 234 `secBreadth(H, i, h)`
  - 243 `hullRest(H, D, zW)`
  - 266 `hullTrimmed(H, D, zG, L0, key)`
  - 289 `hullX(R)`
  - 304 `hullStep(H, R, X, eta, deta, dt, o)`

## `src/js/core/03d-quota.js` (825 linjer)

Quotas for cod, haddock and saithe north of 62° N. The regulation as it stands from 27 November 2026 (J-209-2026, which replaces

- **1** Quotas for cod, haddock and saithe north of 62° N. The regulation as it stands from 27 November 2026 (J-209-2026, which replaces
  - 42 `norQuota(sp, tac)`
  - 53 `codChain(N, REG = REG26)`
  - 61 `tacOf(sp, y)`
  - 64 `yearQuota(y)`
- **83** the closed group: quota lengths the game sells, with J-187-2026's quota factors and quantities (§§ 16, 18, 19). Cod is a fixed
  - 117 `licQ(l, H, len)`
  - 132 `sellerCod(id, H)`
  - 139 `openUsedSave(q)`
  - 141 `openUsedLoad()`
  - 151 `makLimit(acc)`
  - 153 `makNoAccess()`
  - 157 `freshQuota()`
  - 158 `licStart(lic)`
- **159** the stocks and the total quotas year by year. History and the advice for 2027 from the Institute of Marine Research (hi.no,
  - 202 `kystAt(T, y)`
  - 203 `kystF(lat, H)`
  - 211 `stockYear(sp, y, sd)`
  - 228 `ssbAt(sp, H)`
  - 229 `stockF(sp, H)`
- **231** the open group's season. About 2 100 boats fish the group quota down a day at a time (more in the skrei season and on days
  - 242 `qyOf(y)`
  - 249 `qyBoats(Y, y)`
  - 250 `qyStep(Y, y, d)`
  - 268 `quotaNewYear(y)`
  - 274 `qyAt(H)`
  - 276 `codStopDoy(y)`
  - 277 `openMaxAdd(H)`
- **278** the open group's two additions to the cod quota (KV1, steg 148, 25.11.2026; J-161-2026 §§ 22 and 23, read on fiskeridir.no
  - 297 `portKom(pt)`
  - 308 `kystOrd(pid)`
  - 310 `openAdd(H)`
  - 314 `codGroupKg(before, codQ, lim, kyst)`
  - 317 `openAddNews(H)`
  - 335 `ffPlan(y, acc)`
  - 347 `ffPct(H, acc)`
- **350** the closed group's register: a fixed number of rights (1 622 in the cod fishery north of 62° N on 17.10.2025, case document
  - 368 `npcReg()`
  - 370 `regSend(fn, id)`
  - 375 `regTake(id)`
  - 377 `regFree(id)`
  - 379 `regSeller(id, H)`
- **381** structure quotas (forskrift om spesielle kvoteordninger for kystfiskeflåten, J-244-2025): quota lengths 11–27.99 m may buy a
  - 389 `structFits(l, add)`
  - 390 `structRoom(l, id)`
  - 391 `structPrice(id, H)`
  - 393 `structIn(l, id, H)`
  - 394 `licExtra(l)`
  - 396 `structExpire(l, y)`
- **397** the special scheme for quota lengths under 11 m (kap. 2, from 2025): an owner with two such boats, both owned since the year
  - 400 `twoOK(la, lb, y)`
- **401** quota cooperation (J-187-2026 § 31): two closed-group boats under 11 m with different owners; both owners aboard, the passive
  - 417 `coopWhy(l, y)`
  - 429 `coopLend(l, H, landed)`
  - 430 `coopOffer(H)`
  - 431 `coopOK(l, y)`
- **433** the ocean permits (H1 of docs/planer/havsteget.md, 03.11.2026). Jonas' choices the same day: V1 A (the autoliner first), V2 B
- **456** the trawlers' and the conventional ocean vessels' regulation year by year, as data (steg 32a, 23.12.2026): the years adopted after 2026,
  - 464 `havRow(id, y)`
  - 466 `havYq(id, y)`
  - 471 `havVesT(sp, H)`
  - 489 `codFlexTurn(l, q, y)`
  - 498 `codFlexNewYear(q, y, l = S.lic, nm = S.boatName)`
  - 504 `codFlexOf(l, q, y)`
  - 512 `codFlex(H)`
  - 515 `codOverSay(kg, y)`
  - 523 `coopPart(l, H, q, codQ)`
- **527** the snow crab's regulation year by year, as data (V4 of docs/planer/havsteget-h3-snokrabbe.md, Jonas 06.11.2026: «Gjør det som blir
  - 547 `snoQuota(H)`
  - 549 `snoRoom(H)`
  - 552 `snoFlexNewYear(q, y)`
  - 558 `snoYear(y)`
- **575** the quota price that lives (KM5 of docs/planer/kvotemarkedet.md, steg 64; Jonas 07.11.2026, V4 B: «V4, anbefalt»)
  - 597 `kpkOut(H, y)`
  - 605 `kpkCodIx(H)`
  - 608 `kpkAt(H)`
  - 618 `havLicFor(type)`
  - 620 `havF(id, sp, y)`
  - 630 `havGroup(id, y)`
  - 633 `havQ(l, H)`
  - 643 `havLicWhy(type)`
  - 651 `havOffer(id, H)`
  - 654 `havValue(l, H)`
  - 668 `snoLicValue(y)`
  - 674 `havPrice(type, H)`
  - 676 `havLicTake(type, H)`
- **680** ling and tusk for vessels of 28 m and over (H2a of docs/planer/havsteget-h2-autoline.md, 05.11.2026). J-128-2026 (2026) and the
  - 688 `lbStop(y)`
  - 692 `lbShare(sp, H)`
  - 694 `lbNews(H)`
- **702** Greenland halibut (blåkveite) for vessels under 28 m (J-241-2025, the regulation for 2026; docs/blakveite.md 2-3, 07.10.2026)
  - 710 `bkSeason(y)`
  - 713 `bkOpen(H)`
  - 724 `bkDirect(H, len)`
  - 726 `bkState(H)`
  - 729 `bkAllow(H, bk, all)`
  - 734 `bkLanded(H, bk, all)`
  - 736 `bkNews(H)`
- **742** cod south of 62° N (Ø10c, steg 68, 11.11.2026; docs/systemer/kvoter-og-regler.md 5.28e). Forskrift 19. desember 2025 nr. 2805 om
  - 778 `sorOpenId()`
  - 779 `sorAcc()`
  - 787 `bycPut(c, sp, kg)`
  - 788 `sorThs()`
  - 793 `sorSei()`
  - 794 `sorSeiOff(kg)`
  - 797 `bycLost(f, sp)`
  - 801 `sorCodAboard()`
  - 804 `sorRoom(k, q, acc)`
  - 806 `sorAb(k)`
  - 808 `sorLeft(k)`
  - 815 `sorConf(byc, codHold, q, acc)`
  - 824 `sorLanded(q, ok)`

## `src/js/core/03e-rules.js` (806 linjer)

The rules along the coast (R2 of the rules plan, 05.10.2026). rulesAt() takes a place, a time, the boat's length, the gear and the

  - 32 `ruPip(rings, x, y)`
  - 33 `ruIn(P, x, y)`
  - 39 `ruBlock(bx, by)`
  - 57 `ruBits(p)`
  - 74 `ruSeaBlock(bx, by)`
  - 88 `ruSea(p)`
  - 92 `ruShelf(p)`
  - 97 `ruSkag(p, b = ruBits(p)`
  - 108 `ruNsjo(p, ll = LL(p)`
  - 127 `zoneLic(c)`
  - 128 `zoneLicApply(c)`
  - 132 `insideFjord(p)`
  - 133 `insideBaseline(p)`
  - 141 `lenArea(len)`
  - 151 `blDist(p)`
  - 157 `ruHom(p)`
  - 164 `landsdel(p)`
  - 165 `landsdelNo(p)`
  - 168 `delNo(p)`
  - 171 `ruLok(p)`
  - 173 `ruZone(p)`
  - 174 `ruAt(id, p)`
  - 176 `ruLineName(ref)`
  - 211 `ruSnvLokal(p, md, H, sp)`
  - 231 `kcQuota(ll)`
  - 248 `ruSeaRules(c, q, ll, md, add)`
  - 323 `rulesAt(q)`
  - 324 `rulesAtNo(q)`
  - 622 `f26In(f, ll)`
  - 644 `ruMeshNow()`
  - 649 `ruBycWarn(k, pc)`
  - 660 `ruByc(q)`
  - 661 `ruMinSize(sp, p)`
  - 662 `fjordLimits(p, H)`
  - 663 `ruBycNo(q)`
  - 679 `ruBlockMsg(q)`
  - 681 `ruMinSizeNo(sp, p)`
  - 686 `fjordLimitsNo(p, H)`
  - 718 `ruCtx()`
  - 722 `ruNow()`
  - 733 `ruLayerBlock(bx, by, q, budget, tail)`
  - 747 `ruWpQ(w)`
  - 752 `ruWpMsg(w)`
  - 759 `ruOpenNear(p, q, maxKm)`
  - 768 `ruTips()`
  - 799 `stedNo(p)`

## `src/js/core/03f-fiske.js` (499 linjer)

The fishing along the coast as it really was, and where the fish is from it (B2 of docs/planer/bestand-og-flaate.md, 01.11.2026).

  - 33 `fkData()`
  - 39 `fkIndex(fs)`
  - 46 `fkCell(sp, area, m, gear, lg)`
- **54** the location of a 2 km cell (ruLok kept per cell, plan 5b: looked up per cell and hour, not per point)
  - 56 `lokCands(bx, by)`
  - 63 `lokOfCell(p)`
- **71** the migrations (MIG): HI's descriptions, as curves of time and place
- **120** where the fish swim: the heading of the schools and of the good patches, by species, season and place
  - 129 `migOffshore(lat, lon)`
  - 137 `migHeading(sp, lat, lon, mf)`
  - 153 `migNode(si, sp, ix, iy, k, T, mw, kind)`
  - 163 `migDir(sp, p, k, T, mw, kind)`
  - 170 `mfOfH(H)`
- **172** the fish up and down in the water: by night most species rise from the bottom (HI; the diel vertical migration)
  - 178 `cellNight(c, H)`
  - 182 `vertZ(sp, night)`
  - 195 `jigHighF(sp, p, H)`
  - 209 `taskeAv(c, H, fk)`
  - 223 `fkaData()`
  - 251 `teineAv(T, c, H, fk)`
  - 269 `teineHere(T, p)`
  - 270 `krepsAv(c, H, fk)`
  - 271 `krepsHere(p)`
  - 272 `hummerAv(c, H, fk)`
  - 273 `hummerHere(p)`
  - 274 `breiflabbAv(c, H, fk)`
  - 275 `lepAv(c, H, fk)`
  - 276 `lepHere(p)`
  - 277 `jigMakF(sp, p, H)`
  - 278 `gearVertF(sp, key, p, H)`
  - 286 `biteF(sp, p, H)`
- **292** the field from the notes: per species a Float32Array of locations × 12 months against Senja (NaN: no figure)
  - 294 `fkNeighbours()`
  - 302 `fkBuild()`
  - 386 `fkMonth(H)`
  - 388 `fkAt(a, l, T)`
  - 390 `skreiFront(lat, H, T)`
  - 396 `skreiPulse(c, H, T)`
  - 427 `areaMon(sp, l, fk)`
  - 428 `fkAvail(sp, q, T)`
  - 467 `areaF(sp, p, H)`
  - 473 `skreiShare(p, H)`
  - 480 `skreiFlow(K, H)`
- **487** the sea's warmth: the fish go deeper when the surface is warmer than they like (B4, 02.11.2026)
  - 494 `tempDepthK(sp, c, H)`

## `src/js/core/03g-trykk.js` (211 linjer)

The fleet's pressure and the stock's baseline (B3 of docs/planer/bestand-og-flaate.md, 02.11.2026). The whole Norwegian fleet takes

  - 52 `trkAreas()`
  - 67 `trkCellW(c)`
  - 74 `trkSkreiMonths(D)`
  - 82 `trykkYear(sp, y)`
  - 137 `trkBiomass(sp, y, notes)`
  - 144 `trykkOpenScale(H)`
  - 153 `trkPlayersF(sp, y, Y)`
  - 163 `trkMonth(h)`
  - 169 `trkCell(c, H)`
  - 197 `fleetF(sp, p, H)`
  - 198 `fleetU(sp, p, H)`
  - 200 `baseAt(p, sp, H)`
  - 206 `skreiLeft(H)`

## `src/js/core/03j-felt.js` (205 linjer)

The fish on the fishing grounds as the good spots stand in the sea (Ø14 F2 of docs/planer/fangstfelt.md, 08.11.2026). Jonas 07.11.2026:

  - 31 `feltGeo()`
  - 55 `feltSd(g, x, y)`
  - 68 `feltBlock(ix, iy)`
  - 97 `feltAt(p)`
  - 110 `feltPull(g, H)`
  - 118 `feltLiftP(sp, q, H, T)`
  - 127 `feltG(EP, EP2)`
  - 133 `feltLoc(l)`
  - 189 `feltWlOf(l, sp, m)`
  - 190 `feltWl(c, sp, T)`
  - 196 `feltCellOf(c)`
  - 198 `feltCellW(c, s, M)`

## `src/js/core/03h-is.js` (70 linjer)

---------- the sea ice by month (Havsteget H1b R5, V3 A; Jonas 03.11.2026: «iskanten etter måned») ----------

- **1** the sea ice by month (Havsteget H1b R5, V3 A; Jonas 03.11.2026: «iskanten etter måned»)
  - 24 `seaIceMonth(H)`
  - 29 `seaIceCell(A, p)`
  - 35 `seaIceAt(p, H)`
  - 57 `seaIceLim(V)`
  - 59 `seaIceShut(p, H, V)`
  - 61 `seaIceOnLeg(a, b, H, V)`

## `src/js/core/03i-kvotemarked.js` (176 linjer)

Kvotemarkedet, the core (KM1 of docs/planer/kvotemarkedet.md; Jonas 07.11.2026: V1 A, V2 A, V3 A, V4 B, V5 A)

- **1** Kvotemarkedet, the core (KM1 of docs/planer/kvotemarkedet.md; Jonas 07.11.2026: V1 A, V2 A, V3 A, V4 B, V5 A)
  - 41 `kmKf(item)`
  - 43 `kmCod(item, H)`
  - 47 `kmTakst(item, H)`
- **59** the free right (V2 A, § 7): a right in the company without a boat, at most two game years, then back to the register
  - 63 `kmFree(H)`
  - 74 `kmFreeAdd(item, H)`
- **77** why it cannot be put out (a word), or null. src = {v, kind:'right'|'struct'|'two', i} for a boat's, {free:i} for a free right
  - 81 `kmWhy(src, H)`
- **95** the good as it travels (to the server and the buyer): nothing about who. A right takes its structure quotas and this year's catch on
  - 98 `kmPack(src, H)`
  - 107 `kmShare(u, l, s)`
- **108** the seller's side: the right or the structure quota leaves the boat (or the free right the company). The boat stays in the company
  - 110 `kmOut(src, H)`
- **123** the buyer's side. to = {v, how}: put (the right on a boat without one: she joins the closed group), struct (structured onto a boat
  - 127 `kmApply(item, to, H)`
  - 156 `kmStructWhy(l, item)`
  - 163 `kmLenWhy(item, len)`
- **164** why the buyer cannot take it (a word), or null. to = {v, how}; kr0 what the bid binds:
  - 167 `kmBuyWhy(item, to, kr0)`

## `src/js/core/03k-hav-fft.js` (153 linjer)

---------- the short sea as a wave field: FFT tiles (Bølgene B1, docs/planer/bolgene.md, 12.11.2026) ----------

- **1** the short sea as a wave field: FFT tiles (Bølgene B1, docs/planer/bolgene.md, 12.11.2026)
  - 23 `hfftRot(t0, t1, M)`
  - 25 `hfftHash(i)`
  - 30 `hfftLgam(x)`
  - 39 `hfftSp(L0)`
  - 46 `hfftPlan(N)`
  - 53 `hfft1(p, re, im, o, st)`
  - 62 `hfft2(p, re, im)`
  - 68 `hfftSpec(T, P)`
  - 98 `hfftFrame(T, t, out, W, outD)`
  - 125 `hfftCapFit(o1, n1, s1, o2, n2, s2, gs, n, w2 = 1, two = false)`
  - 144 `hfftMips(out, N)`

## `src/js/core/03l-room.js` (360 linjer)

Handlingsrommet: one layer between the rules and the screen (steg 149, K1 of docs/planer/regler-i-klartekst.md)

- **1** Handlingsrommet: one layer between the rules and the screen (steg 149, K1 of docs/planer/regler-i-klartekst.md)
  - 28 `confTi(conf, ti)`
  - 35 `confPay(conf, ti)`
  - 41 `landConf(H, q, acc)`
  - 44 `confFill(R)`
  - 48 `landConfNo(H, q, acc)`
  - 103 `confMore(sp, kg, H, how)`
  - 112 `relNow(sp, H)`
- **114** the stage (plan 4.2): 1 the open group, 2 blad B reached, 3 a right in the company, 4 a coastal vessel, several boats or a
  - 117 `rmStage()`
- **126** the open group's cod limit now for a boat of this length (codLimitNow for a boat that is not the bound one)
  - 127 `rmOpenLimit(len, H)`
- **133** the meters: a row for each quota or cap that binds the bound boat now.
  - 144 `rmMeters(H)`
  - 145 `rmMetersNo(H)`
- **175** the rules where the boat is (ruNow), with her group and her cod quota laid on top. ruNow is not changed: it knows the place, the
  - 181 `rmCod(H)`
  - 189 `rmRel()`
  - 194 `rmNow(H)`
- **204** the warnings at sea (steg 150, K2): what is new to say about the quotas now, each once. A species' quota at 80 % (once a year),
  - 209 `rmWarn(H)`
- **225** what a purchase changes, worked out without changing anything (no vessel is bound: it reads the boats' own fields). offer:
  - 235 `rmBuy(offer, H)`
- **280** the words (plan 4.5, V3 A; Jonas 25.11.2026: «Vi må gjerne bytte ut ord til noe som er mer forståelig for brukerne … mens det
  - 298 `rmTermL(key, first)`
  - 299 `rmTerm(key, first)`
- **301** why can I not? One table for the reasons a purchase or a move can give: the words deal() (notes, eq, cap), kmBuyWhy and kmWhy
  - 354 `rmWhy(code, ctx)`

## `src/js/core/04-crew.js` (877 linjer)

crew: people with skills, habits and moods

- **1** crew: people with skills, habits and moods
  - 12 `crewHome()`
  - 34 `pickW(pairs)`
  - 35 `crewAge()`
  - 37 `skreiSeason(H)`
  - 40 `crewDerive(c)`
  - 41 `genCrew()`
  - 56 `deckSkills(ex)`
  - 59 `crewUpgrade(c)`
- **60** the share system of the coastal fleet (Økonomi 2, Ø2, 27.10.2026; docs/planer/okonomi/02-design.md)
  - 114 `lotMigrate(c)`
  - 124 `oppgPct(T, n, len)`
  - 138 `lottFishery(b = S.boat)`
  - 141 `lottM(n, len, fishery = 'juksa')`
  - 152 `tripOf(b = S.boat)`
  - 153 `tripAdd(b, k, kr0)`
  - 154 `tripCost(b = S.boat)`
- **157** the trip's line on the landing note and in the deck log (Ø8b S2, V2 A and V4 A in docs/planer/spillbarhet-fangst.md, Jonas
  - 167 `tripSum(T)`
  - 183 `tripWhy(W)`
- **227** the trip's limits on an ocean vessel (H2b of docs/planer/havsteget-h2-autoline.md, 05.11.2026). The fuel, the bait, the hooks for
  - 233 `tripHome(b = S.boat)`
  - 238 `tripLeft(b = S.boat)`
  - 256 `tripHour()`
- **266** the ocean vessel's crew as anonymous teams (H2b of docs/planer/havsteget-h2-autoline.md, V3 A; Jonas 05.11.2026: the teams
  - 279 `lagOf()`
  - 289 `lagPeople()`
  - 306 `lagOnDeck(H, under)`
  - 311 `lagMeal()`
  - 314 `lagLanded(kr)`
- **328** the provisions of an ocean vessel (H2b; Jonas 05.11.2026: «Fylles ved avgang»): the ship's chandler fills the stores aboard when she
  - 337 `provOf(b = S.boat)`
  - 338 `provFill()`
  - 344 `provMinute()`
  - 346 `crewHireWhy()`
  - 349 `lottParty(forCatch = false)`
  - 362 `lottSplit(D)`
  - 382 `payMates()`
  - 387 `weekKr(len)`
  - 388 `lotWeek(c, H = S.t / 60)`
  - 394 `crewAboard(H, all)`
  - 397 `biDaysTxt(c)`
  - 400 `crewBiOff(H)`
  - 402 `crewEff(c, H, hs, g = 'juksa')`
- **409** what lifts or drags a person's effort just now, besides what they can and who they are (Jonas 23.10.2026: «dette skal være dynamisk
  - 415 `crewDrive(c, H, hs)`
  - 444 `crewDrag(c, H, hs)`
  - 453 `crewEffort(c, H, hs)`
- **460** samhold: how the crew aboard pull together (Jonas 23.10.2026: «Samhold ja, men det må gjøres intuitivt»), 0-100 per vessel (S.team,
  - 465 `crewTeam()`
  - 470 `teamHour(H, on, hs, food)`
  - 489 `teamLine()`
  - 497 `teamEff(team, me = true, g = 'juksa')`
  - 499 `compat(a, b)`
  - 512 `crewById(id)`
  - 515 `holdNet()`
  - 524 `crewSettle(c)`
  - 542 `crewQuit(c, why, whyEn)`
- **545** Ø11.9 the employment agreement (L7; docs/systemer/sjofart-og-lover.md 2.4 and kap. 10): skipsarbeidsloven, LOV-2013-06-21-102
  - 556 `avtAddMonths(t, n)`
  - 562 `crewAvt(c)`
  - 569 `crewPos(c)`
  - 572 `crewFrist(c, t = S.t)`
  - 585 `crewNotice(c, gr)`
  - 594 `crewOppTick(c)`
  - 602 `crewStay(c)`
  - 614 `crewGrunn(c)`
  - 622 `crewLetGo(c)`
  - 645 `crewMoveTrip(from, to)`
  - 652 `crewMove(c, vid)`
- **677** Named folk on the coast (Jonas 06.11.2026): real people who have asked to be in the game, as crew to hire at their home quay
  - 687 `namedAge(n, H)`
  - 688 `namedMake(n)`
  - 693 `namedTaken(nid)`
  - 694 `namedTick(B)`
  - 703 `borsTick(H)`
  - 713 `crewRumour()`
- **717** the bunk at sea (Mannskapsstyring S3, V4 A, Jonas 09.12.2026; #849: two apprentices on the plastsjark came down from red only at the
  - 736 `bunkCtx(H)`
  - 740 `bunkOrd(X)`
  - 742 `bunkWake()`
  - 745 `bunkTick(H)`
  - 757 `bunkMinute()`
  - 764 `crewSeaFat(c, fishing, workF, night)`
  - 765 `crewTick(H)`
  - 838 `codRoom(H)`
- **840** the crew fly to and from Svalbard (H1b R7, 05.11.2026; docs/planer/havsteget-h1b-rammen.md V4 B)
  - 854 `flyIn(c)`
  - 863 `flyOut(c)`
  - 871 `flyTick()`

## `src/js/core/05-vessels.js` (1786 linjer)

---------- other vessels (deterministic, so every player sees the same traffic) ----------

- **1** other vessels (deterministic, so every player sees the same traffic)
  - 4 `prepRoute(r)`
  - 5 `atRoute(R, s)`
  - 23 `hashStr(t)`
  - 25 `berthSlot(q, key, big)`
  - 38 `berthShift(p, key, big)`
  - 46 `fleetBerth(i)`
  - 59 `fleetOff(f, p)`
  - 63 `fleetState(i, H)`
  - 72 `fleetState0(i, H)`
- **100** the NPC traffic along the coast (part 5 of the coast-wide plan, 03.10.2026; the user: full traffic along the coast, but only
  - 117 `coastWay(b, moored, m0)`
  - 141 `coastCells(a, z)`
  - 157 `coastWayAt(w, u, back)`
- **164** One national coastal fleet (L2/N1 of docs/planer/bestand-og-flaate.md, 02.11.2026)
  - 173 `flaateData()`
  - 179 `flaateApply(t)`
  - 200 `openDone(day0)`
  - 205 `heldShare(lg)`
  - 211 `coastGround(G, dI, i, H)`
  - 216 `coastState(b, H, hod = hodOf(H)`
- **262** where a coast boat lies at home (Jonas 18.10.2026: «npc-båter mange plasser er plassert i landmassen når de ligger ved kai»;
  - 281 `unitHit(x, z, r)`
  - 289 `dockInHarbour(x, z)`
  - 295 `moorBlocked(x, z, r)`
  - 304 `moorFree(p, hd, L, B, others)`
  - 322 `quayClear(f, a, L, out, others)`
  - 339 `docksIn(x0, z0, x1, z1)`
  - 340 `dockFree(d, others, placed)`
  - 364 `moorAround(h, p)`
  - 371 `moorHarbour(h)`
  - 458 `moorKey(h)`
  - 461 `moorStill(h)`
  - 462 `coastMoor(b)`
  - 474 `seaward(p, c)`
  - 476 `coastSpot(gr, dI, i)`
  - 479 `coastCast(b, gr, dI, i, kc, Hc, spot)`
- **493** The coast boats' own gear in the sea (Jonas 02.11.2026: «Garn, liner og annet utstyr skal være synlig og vises i kartplotteren»)
  - 502 `coastGearKind(b)`
  - 508 `coastSet(b, k, pI, i, H)`
  - 517 `coastNear(H, only)`
  - 541 `npcStates(H, only)`
  - 583 `peerName(s)`
  - 586 `peerBoat(s)`
  - 603 `peerRouteStr(p, wps, idx)`
  - 613 `peerRoute(s)`
  - 619 `routeWalk(p, R, d, hd0)`
  - 626 `ptPred(q, w, t)`
  - 641 `ptPose(T, now)`
  - 649 `ptTake(q, now)`
  - 663 `peerStates()`
  - 685 `fraOf(search)`
  - 693 `openSum(o, ids)`
  - 710 `newState()`
  - 724 `log(no, en, k)`
  - 726 `navHour()`
  - 753 `nearestPort(p, type)`
  - 756 `nearestYard(p, type)`
  - 758 `step()`
  - 780 `holdMinute(H, p)`
  - 789 `vesselStep(H)`
  - 892 `plantFuel(b)`
  - 895 `sailV(H, hs)`
  - 911 `sail(H, W, hs)`
  - 953 `sailWaiting()`
  - 954 `sailReplan(pl, b, gp)`
  - 1010 `iceWhy(p, tried)`
  - 1012 `sailStop(pl, b, why)`
  - 1026 `planPortStuck()`
  - 1027 `planPortFree()`
  - 1038 `haltPlan(need)`
  - 1048 `arrive(w)`
  - 1073 `unstuckWhy()`
  - 1079 `unstuckSpot()`
  - 1092 `agFree()`
  - 1108 `refloatSpot()`
  - 1117 `unstuck(at)`
- **1132** making fast and casting off with people (OB2, 09.11.2026; docs/planer/om-bord.md F1-F3): the short spells round a quay, on the
  - 1140 `moorPhase(b)`
  - 1155 `dock(pid, berth)`
  - 1184 `catchFactors(H, W, hs)`
  - 1197 `stockDev(p, sp)`
  - 1203 `fish(H, W, hs)`
  - 1329 `endFishing(why)`
  - 1352 `bycHere(how)`
  - 1356 `bycAdd(sp, kg, how)`
  - 1360 `bycConf()`
- **1363** the catch taken on purpose over the quota (steg 161, V1 of docs/planer/vederlag-tilsiktet.md; Jonas' choices V-A, V-B, V-C 29.11.2026)
  - 1378 `tiMain(p, H)`
  - 1389 `tiFull(sp, kg, H, at)`
  - 1406 `catchIntent(sp, p, H, kg)`
  - 1415 `setIntent(p, H, gear)`
- **1416** the warnings, before the fish is taken and as it is (steg 162, V2 of docs/planer/vederlag-tilsiktet.md): the same words everywhere
  - 1427 `tiHere(p, H)`
  - 1437 `tiWarn(sps)`
  - 1447 `tiTold(sp)`
  - 1454 `catchTi(sp, kg, opt)`
  - 1461 `addCatch(sp, kg, cls, hook, opt)`
- **1492** work on deck: gutting and icing take hands and time
  - 1511 `deckHands()`
  - 1514 `deckPending()`
  - 1515 `deckEta(hands)`
  - 1521 `moveKg(x, kg, patch)`
  - 1529 `iceMinute()`
  - 1536 `iceOut(out)`
  - 1542 `deckMinute()`
- **1567** lying to in a storm (H1b R8, 05.11.2026)
  - 1589 `quayFar(b)`
  - 1593 `lieTo(W, hs)`
  - 1600 `lieToStep(W, hs)`
  - 1610 `risk(W, hs)`
  - 1644 `hullRepair()`
  - 1647 `svcOverdue()`
- **1648** the rescue boat (plan E3, 05.10.2026)
  - 1677 `rescueBases()`
  - 1686 `rescueBase(p)`
  - 1693 `rescueAis(H)`
  - 1697 `rescue(keepCatch)`
  - 1724 `towSea(p)`
  - 1732 `towRoutes(b)`
  - 1750 `towStep(H)`
  - 1766 `towDone(t)`
  - 1775 `towPose(frac)`

## `src/js/core/05b-ferje.js` (197 linjer)

The car ferries along the whole coast (Ø15 N3 of docs/planer/npc-flaaten.md, 11.11.2026; docs/systemer/npc-trafikk.md 4.18). Every

  - 44 `ferjeInit()`
  - 70 `ferjeFind(a, b, y = 0)`
  - 74 `ferjeChain(s, W)`
  - 98 `ferjeHop(s, a, b)`
  - 106 `ferjeSailed(s, v, H0)`
  - 117 `ferjeDock(R, o)`
  - 118 `ferjeAt(s, v, w, ok)`
  - 137 `ferjeClock(H)`
  - 142 `ferjeName(s, vi)`
  - 151 `ferjeStates(s, H, wx = true, C = ferjeClock(H)`
  - 171 `kystStates(H, only)`
  - 185 `ferjeNear(H, only)`

## `src/js/core/05c-air.js` (242 linjer)

---------- aircraft over the coast (plan E4, 05.10.2026) ----------

- **1** aircraft over the coast (plan E4, 05.10.2026)
  - 35 `airLegs()`
  - 47 `airStates(H, p, km)`
- **65** Christmas on the coast (steg 277; Jonas 22.12.2026: «gjøre verden litt mer "julete" … frem mot den ekte 3. januar»)
  - 104 `julaRun(ms, p)`
  - 111 `julaSleigh(ms, R)`
  - 122 `julaAim(R, hgt)`
  - 134 `julaEcho(ms, p, rk, gs)`
- **145** what he drops, where he hides, and the hats (steg 296, Jonas 22.12.2026: «Kjør på med pakke 2»)
  - 156 `julaTur(ms = julaMs()`
  - 161 `julaCelle(i, cx, cy)`
  - 170 `julaPakker(ms, p, R)`
  - 177 `julaVed(ms, a, b, L = 10)`
  - 182 `julaPaa(ms, W, L)`
  - 193 `julaVei(a, p)`
  - 201 `julaGave(key)`
  - 211 `julaGi(g)`
  - 217 `julaTa(q, ms = julaMs()`
  - 226 `julaHavn(p, R = 2000)`
  - 231 `julaNisse(id, p, ms = julaMs()`
  - 238 `julaFant(N)`

## `src/js/core/05d-hav.js` (268 linjer)

The ocean fleet as NPCs (H1 of docs/planer/bestand-og-flaate.md, 02.11.2026)

- **1** The ocean fleet as NPCs (H1 of docs/planer/bestand-og-flaate.md, 02.11.2026)
  - 25 `havHeld(s)`
  - 26 `havData()`
  - 49 `havTrip(s, k)`
  - 50 `havTrip0(s, k)`
  - 59 `havOpen(g, d)`
  - 72 `havIceClear(a, b, H)`
  - 73 `havIceWay(a, b, H)`
  - 94 `havWay(s, gi, pi, H0)`
  - 107 `havWay0(s, gi, pi, key)`
  - 123 `havLeg(a, b)`
  - 137 `havBerth(s, pi, H)`
  - 146 `havV(s, tr)`
  - 150 `havVisitors(pi, H)`
  - 164 `havLand(s, tr)`
  - 165 `havLand0(s, tr)`
  - 174 `havFish(s, k, u, g)`
  - 215 `havState(s, H, near)`
  - 240 `havNear(H, only)`

## `src/js/core/05e-sjovei.js` (1265 linjer)

---------- the rules of the road: who gives way, and the NPCs and Autonav that do (Ø11.1, docs/systemer/sjofart-og-lover.md) ----------

- **1** the rules of the road: who gives way, and the NPCs and Autonav that do (Ø11.1, docs/systemer/sjofart-og-lover.md)
  - 66 `colregLim(La, Lb)`
  - 72 `colregCls(n)`
  - 85 `colregHav(s, A)`
  - 93 `colregOwnCls(b)`
  - 102 `colregAisSt(n)`
  - 123 `colregSit(a, b, o = {})`
  - 165 `sjvNeed(R, hd, sg, want, mover, gs = 1)`
  - 176 `sjvSide(R, hd, mover, want, gs)`
  - 186 `sjvSide19(rel, ov)`
- **188** the manoeuvre laid over the shared course (npc-flåten 4 A): a fixed direction off the track, ramped at the turn's rate, held,
  - 191 `sjvOffAt(E, H)`
  - 199 `sjvPhase(E, H)`
  - 205 `sjvLagAt(E, H)`
  - 214 `sjvThen(n, q, k)`
  - 218 `sjvPose(n, E, H)`
  - 239 `sjvLive()`
  - 241 `sjvOwn()`
  - 257 `sjvNarrow(n, H)`
  - 266 `sjvRoom(n, nx, ny, k)`
  - 279 `sjvRoomOn(n, E, H)`
  - 292 `sjvRoomOwn(a, nx, ny, k)`
  - 309 `sjvBackClear(M, Q, lim, gs)`
  - 325 `sjvLead(R, v)`
  - 328 `sjvBackNpc(n0, n, E, H)`
  - 335 `sjvBackOwn(A, O)`
  - 341 `sjvStart(n, R, H, mover, why, own, id)`
- **354** Ø11.2: the sight, the lanterns and the sound signals (pure; sjvEval and the views use them)
  - 358 `sjvLampNm(k, L)`
  - 369 `sjvLightNm(D0, vis)`
  - 376 `sjvSeenKm(L, vis, dark)`
  - 378 `sjvHearNm(L)`
  - 383 `sjvFogPat(c, v, L)`
  - 392 `sjvManPat(side, slow)`
  - 397 `sjvLanternSt(n)`
  - 399 `sjvMinKn()`
  - 402 `sjvSafeMs(dM)`
  - 408 `sjvVisAt(H, p)`
  - 409 `sjvDark(H, p)`
  - 413 `sjvSig(id, pat, p, L, own)`
  - 421 `sjvFogSigs(H, list, A, gs, vis, dark)`
  - 439 `sjvFogCapV()`
  - 446 `sjvCapV()`
- **448** one look: the encounters round the boat you follow (at most once a game tenth of a minute, a real second)
  - 449 `sjvEval(H, list)`
  - 593 `sjvNearMiss(n, R, clr)`
  - 601 `colregNpc(H, out, only)`
  - 615 `sjvTrack(list)`
- **617** Autonav
  - 621 `sjvFresh(model)`
  - 631 `sjvAuto(d, h, ds, T)`
  - 652 `sjvSail(pl, b, left)`
  - 673 `sjvCreep(pl, b, L, v)`
- **682** the warning's words (the strip, the box and the card, the chart plotter)
  - 684 `sjvSay(W, how)`
  - 721 `sjvWhen(W)`
  - 723 `sjvWarn()`
- **725** Ø11.3: collisions (sjøloven kap. 8, LOV-1994-06-24-39 §§ 161-164, read on Lovdata 06.11.2026)
  - 750 `sjvHullPts(X, Z, psi, L, B)`
  - 754 `sjvInPoly(P, x, z)`
  - 761 `sjvSat(A, B)`
  - 782 `sjvSatC(A, cx, cz, r)`
  - 791 `sjvMass(n)`
  - 792 `sjvOwnMass(b = S.boat)`
  - 795 `sjvKnEq(kn, mA, mB)`
  - 797 `sjvValue(L)`
  - 802 `sjvMatOf(n)`
  - 805 `sjvOtherCost(kn, L, mat, P)`
  - 815 `sjvOwnLoss(b, c)`
  - 821 `sjvCpa(a, b, gs)`
  - 826 `sjvTrailAdd(id, e)`
  - 844 `sjvFault(T, X)`
  - 911 `sjvFaultWord(w, no)`
  - 922 `sjvFaultSay(F, name, lang)`
  - 933 `sjvSettle(b, F, c, oth, name)`
  - 944 `sjvPaySay(M, F, name, lang)`
  - 952 `sjvKr(x, no)`
  - 954 `sjvFrom()`
  - 958 `sjvTo()`
  - 965 `sjvVhf(n, rec)`
  - 979 `sjvStandBy(n, H)`
  - 990 `sjvBlow(n, kn, E, H, pre)`
- **1022** the manoeuvring model's steps (16b-dyn.js dynContact, by hand and on Autonav)
  - 1025 `sjvClock()`
  - 1032 `sjvNear(H, X, Z)`
  - 1053 `sjvImpulse(d, P, I, ve, vz, m2, gs)`
  - 1064 `sjvTouch(b, d, P)`
- **1097** the look's sweep (sjvEval), when the model does not have her
  - 1100 `sjvSweep(n, A, H, gs, on)`
- **1126** Ø11.8: the fairway: the speed limits and the cardinal marks (docs/systemer/sjofart-og-lover.md kap. 9)
  - 1146 `fartMd(H)`
  - 1148 `fartInSeason(s, md)`
  - 1150 `fartRunsFrom(b)`
  - 1160 `fartRuns()`
  - 1170 `fartInArea(i, cx, cy)`
  - 1176 `fartAt(p, H)`
  - 1195 `fartLegKn(pl, p, L, H)`
  - 1204 `fartCapMs()`
  - 1215 `farvWrongSide(p, marks)`
  - 1225 `farvLook(H)`
  - 1254 `farvRec(r)`
  - 1257 `farvWarn()`
  - 1258 `farvSay(w, how)`

## `src/js/core/05f-kjolvann.js` (69 linjer)

The boat's wake as one profile (issue #461, 08.12.2026): what the sea shader and the foam map draw behind her follows from the

  - 23 `wakeProfile(b, kn, sea, gfx, yr)`
  - 48 `hullWay(b)`
  - 62 `slowWater(b, way, ca)`

## `src/js/core/06-services.js` (398 linjer)

---------- services behind the phone ----------

- **1** services behind the phone
  - 9 `coverage(p)`
  - 19 `crewAsk(ask, q, old)`
  - 21 `msg(from, no, en, x)`
  - 24 `radio(no, en)`
  - 25 `radioForecast(H)`
  - 42 `memberTick(H)`
  - 56 `hourly()`
  - 86 `skipPort(i)`
  - 90 `weekOf(H)`
  - 91 `npcWeekKg(i, w)`
  - 96 `myKg(H0, H1)`
  - 97 `toplist(w)`
- **104** the fishing grounds in the pub and the paper (Ø14 F3 of docs/planer/fangstfelt.md, 11.11.2026)
  - 111 `rumourAt(pt, H)`
  - 125 `rumourNeed(pt)`
  - 133 `feltSeasonIn(near, mo, H)`
  - 140 `newsThin(hp, day, mo)`
  - 149 `newsForDay(day)`
- **227** standing operations plan: a hired skipper runs a saved route on set days, lands the catch and restocks
  - 229 `autoRestock()`
  - 237 `depart()`
  - 277 `yardStale(j, b)`
  - 285 `finishJob(j)`
  - 319 `fitHours(k)`
  - 322 `jobOk(j)`
  - 327 `queueJob(j)`
  - 336 `jobsDone()`
  - 344 `shelterReturn(W, hsOver)`
  - 374 `startReturn(auto, W, home, hsOver, opsKeep)`
- **396** CORE END

## `src/js/core/06b-coastports.js` (268 linjer)

the fish receivers along the whole coast as harbours (05.10.2026, M2 of the coast plan)

- **1** the fish receivers along the whole coast as harbours (05.10.2026, M2 of the coast plan)
- **19** the registration mark (Malerverkstedet, 07.10.2026): the county's letters, a serial number and the municipality's letters,
  - 30 `regLetters(pt)`
  - 36 `regUsed(f, k, n)`
  - 37 `regOf(b)`
  - 43 `regDraw(e)`
  - 56 `callFree(p, n)`
  - 57 `callOf(b)`
  - 76 `bkMerk()`
- **146** which plant stands where (steg 323, 29.12.2026, docs/planer/bygg-2.md)
  - 155 `plantLooks(L)`
  - 178 `plantsNear(p, n = 10)`
- **184** the ocean vessels at the plants (H0 of docs/planer/havsteget.md, 03.11.2026)
  - 191 `portWhy(pt, type)`
  - 222 `innWhy(pt, type)`
  - 230 `placeWhy(pt, type)`
  - 250 `longShips(pt)`
  - 255 `placeRoom(pt, r)`

## `src/js/core/06c-steder.js` (87 linjer)

the tackle shops and the yards along the coast: the other two places of trade (07.10.2026)

- **1** the tackle shops and the yards along the coast: the other two places of trade (07.10.2026)
  - 62 `portServices(pt, berth)`
  - 70 `placesNear(p, kind, n = 3)`
  - 76 `yardLine(pt)`
  - 82 `yardFor(type, pid)`
  - 83 `yardMove()`

## `src/js/core/06d-plan-felles.js` (96 linjer)

The plan's shared parts (Ø12 C, 08.11.2026). The old operations plan (23.10.2026: its engine and its page, DRIFTUI) was

- **1** The plan's shared parts (Ø12 C, 08.11.2026). The old operations plan (23.10.2026: its engine and its page, DRIFTUI) was
- **15** what a place gives: only what the player knows (Jonas 09.10.2026: the plan shows no expected catch; where the fish stand is found by
  - 19 `planMark(p, g)`
  - 20 `planJigRate(p)`
- **22** the legs between the places, found along the fairways (11-route.js leiaRoute) and kept in o.legs: {w [[x, y] …] the points before
  - 29 `drLeg(o, a, ap, b, bp)`
  - 39 `drLegPut(o, key, r, a, b)`
  - 48 `drFetch(o, pairs, vid)`
  - 60 `drWaiting()`
  - 72 `shelterBusy()`
  - 77 `drLegsStale(o)`
- **79** the crew: rested, and had enough (Driftsplan 2's limits, DRP2 in 06g-plan2.js)
  - 81 `drFat()`
  - 82 `drRested()`
  - 83 `drTired()`
- **87** a closed place at the hour H (Jonas 23.10.2026); o: {fields, jigs, rig, jig}. (plan2Check asks it; the quota is not the plan's
  - 89 `drRulesWhy(o, H)`

## `src/js/core/06g-plan2.js` (809 linjer)

Driftsplan 2: the day is the plan (26.10.2026, docs/planer/driftsplan-2/02-design.md). Part 1: the model, the day and the check.

- **1** Driftsplan 2: the day is the plan (26.10.2026, docs/planer/driftsplan-2/02-design.md). Part 1: the model, the day and the check.
  - 46 `p2When(H, H0)`
  - 57 `p2MeRate(pid, anchor)`
  - 68 `p2MeRestH(e, rate)`
  - 73 `p2Units(kind, lk)`
  - 80 `p2Left(o, q)`
  - 82 `p2LineKind(o)`
  - 104 `plan2New(over)`
  - 118 `planBookCost(vid, before)`
  - 133 `plan2Ops()`
- **152** the places: a point, a port, or a key ('H' home, 'Q' the home quay, 'M' the plant, 'A' the rest anchorage)
  - 153 `plan2P(o, k)`
  - 162 `plan2LegH(o, a, ap, b, bp, v)`
- **169** the state the day is reckoned from: where she lies, the hold, the gear in the sea and aboard, the crew, you. Tests pass their own
  - 170 `plan2State(o)`
  - 189 `plan2StateOf(o)`
  - 190 `plan2RestOk(pid)`
  - 192 `plan2Ready(kind, st, lk)`
  - 196 `plan2NextDep(o, H, from)`
  - 206 `plan2Watch(H)`
  - 207 `plan2Roles(st)`
- **213** the ocean vessel's day (H2c of docs/planer/havsteget-h2-autoline.md, 05.11.2026): the autoline in a loop on the fields, round the
  - 224 `p2HavIn(o, st, gear, haulH)`
  - 233 `p2HavShort(o, st, I, dayH)`
  - 248 `p2AutoEnd(o, st)`
  - 259 `planDayAuto(o, H0, st)`
- **315** the day. H0: the hour the day begins (the departure). Returns {t0, steps:[{t, k, …}], end, why:[no, en], skipped:[{id, no, en}]}.
  - 319 `p2TripLen(o)`
  - 320 `p2TripLast(o, dayIndex)`
  - 325 `p2LandsToday(o, dayIndex)`
  - 334 `planFullHold()`
  - 364 `planFjord(kind, standing, H, o)`
- **402** gear of hers in the sea that is on no place of the plan (D4-1b no. 3): set by a plan before this one (the place or the gear changed,
  - 408 `plan2Old(o, st, H)`
- **424** the monkfish's closed season (D4-1b, § 39: no nets for it north of 62° N from 20 December to 20 May, brfClosed): a string of monkfish
  - 431 `p2HaulAt(o, q, H)`
  - 438 `p2Shut(o)`
  - 443 `p2BrfNets(L, q, H, o)`
  - 445 `p2NetTake(o, L, q, H)`
  - 448 `p2NetTys(o, sets, H, more)`
  - 452 `plan2OldNoWay(o, q)`
  - 463 `plan2NoWayTo(o, q)`
  - 476 `plan2OldAt(id)`
  - 478 `plan2NoGear(o, st, kind)`
  - 487 `planDay(o, H0, st, timing)`
- **681** the day as text: [[clock, no, en], …], one line a step, the skipped places and the reason last
  - 682 `planDayText(o, day)`
- **719** the check: errors keep the plan from being switched on, warnings only inform (as driftCheck; the rhythm's rules from Jonas 26.10.2026)
  - 723 `plan2WatchWhy(st, aboard, short)`
  - 740 `p2Kits()`
  - 745 `plan2AccessWarn(o, me)`
  - 752 `plan2Check(o, st)`

## `src/js/core/06h-plan2-engine.js` (1038 linjer)

Driftsplan 2, part 2: the engine (26.10.2026, docs/planer/driftsplan-2/02-design.md chapter 2). It follows the day that planDay

- **1** Driftsplan 2, part 2: the engine (26.10.2026, docs/planer/driftsplan-2/02-design.md chapter 2). It follows the day that planDay
  - 8 `plan2Key(o)`
  - 11 `plan2Here(o)`
  - 23 `plan2TideMin()`
  - 24 `plan2LegOk(o, a, ap, b, bp)`
- **32** is the plan being made? o.building is saved with the state, so a page closed or reloaded while a plan was being made came back
  - 37 `plan2Building(o)`
- **42** making the plan: the plant, the anchorages, the legs and the shelter ports. Async; cb(err) when done
  - 48 `p2Bound(vid, it)`
  - 49 `plan2Make(o, cb)`
- **109** what the plan says, waits for and stops at
  - 115 `plan2TiSay(sps)`
  - 123 `plan2ActWhy(w, why)`
  - 125 `plan2Abort(o)`
  - 128 `plan2Wait(o, k, no, en, until, open)`
  - 134 `plan2Stop(o, k, no, en, fix)`
- **140** the plan's own log (#539; 9 of 22 reports on the plan said it stopped or stood still without them seeing why, and only the last
  - 153 `plan2Note(o, kind, k, no, en)`
  - 166 `plan2Tick(o, H, s)`
  - 180 `plan2DayEv(o, D)`
  - 188 `p2On(vid, fn)`
  - 191 `plan2MakeErr(o, vid, err)`
  - 193 `plan2LogWhen(t, now)`
  - 199 `plan2MetaFit(M, max)`
  - 206 `plan2Brief(o)`
  - 216 `plan2Pause(o)`
  - 227 `plan2Delete(o)`
  - 230 `plan2Start(o)`
  - 242 `plan2HandJig()`
  - 243 `plan2Resume(o)`
  - 252 `plan2CrewWhy(o, work)`
  - 269 `plan2Wx()`
  - 274 `plan2WxAhead(o, H, dur, pts, L)`
  - 288 `plan2WxPts(o, T, from)`
  - 293 `plan2WxWait(o, wx, H)`
  - 300 `plan2WxFirstOk(o, H, dur, pts)`
- **301** shelter without a search (part 3): back the way she came to the last place or port she passed, and from a place the kept leg to its
  - 304 `plan2Shelter(W, hsOver)`
  - 334 `plan2WxHome(o, H, wx)`
- **361** you need rest, and the quay she lies at gives you none (an open boat in shelter at a small harbour, a home quay with no bed), or she
  - 375 `plan2Bed(o, here = plan2Here(o)`
  - 390 `plan2BedMap(o, R, H)`
  - 397 `plan2BedSell(o, B, here)`
  - 402 `plan2BedGo(o, H)`
  - 436 `plan2TakesIn()`
  - 437 `plan2MeIn(o, b, H)`
  - 463 `p2WornLeft(o, pl, H)`
  - 469 `plan2Cut(o, why)`
  - 486 `plan2ToBring(o, H)`
  - 489 `plan2AreaWhy(o, H)`
  - 493 `plan2RulesWhy(o, H, placesOnly)`
  - 508 `plan2RulesOpenAt(o, H)`
  - 510 `plan2ClosedWait(o, st, at, H)`
- **512** the engine: each minute, on each vessel (05-vessels.js calls it)
  - 514 `plan2Step(H)`
  - 523 `plan2Minute(o, H, b)`
  - 546 `plan2Decide(o, H)`
  - 577 `plan2MeRest(o, H)`
  - 589 `plan2SkipGiven()`
  - 599 `p2DayEnd(d)`
  - 601 `plan2Boundary(o, H)`
  - 629 `plan2Spent(o, H)`
  - 642 `plan2NewDay(o, H)`
  - 677 `plan2CostDay(o, r)`
  - 680 `plan2Caught(o, tr)`
  - 681 `plan2StatDay(o, d)`
- **682** a trip: the steps from i0 to the next port call, as waypoints on the kept legs
  - 688 `plan2SetDir(wps, from, a)`
  - 692 `plan2Trip(o, D, i0)`
  - 781 `plan2JobsHold()`
  - 795 `plan2Afloat(o, H, far)`
  - 803 `plan2NoWay(o, H, need)`
  - 820 `plan2Go(o, H, i0)`
  - 891 `plan2BedKeep(pl)`
  - 893 `plan2Sea(o, H)`
  - 948 `plan2WorkStop(o, H, W, hs)`
  - 959 `plan2WorkWait(o, H, wx, pts, port)`
  - 970 `plan2Landed(pid, k)`
  - 982 `plan2Report(pid, kg, total, landed)`
  - 998 `plan2Bait(o, s)`
  - 1018 `plan2Egn(o, s)`
  - 1025 `plan2WatchTick(H)`

## `src/js/core/06i-plan2-sno.js` (236 linjer)

Driftsplan 2 for the snow crab vessel (H3c of docs/planer/havsteget-h3-snokrabbe.md, 06.11.2026)

- **1** Driftsplan 2 for the snow crab vessel (H3c of docs/planer/havsteget-h3-snokrabbe.md, 06.11.2026)
  - 33 `p2SnoLenke(q, k)`
  - 44 `p2SnoFit(q, k)`
  - 57 `p2SnoSeason(H, nL)`
  - 64 `p2SnoQLeft(H, live)`
  - 71 `p2SnoState(o, st)`
  - 78 `p2SnoEnd(o, st)`
  - 95 `planDaySno(o, H0, st)`
  - 205 `p2SnoText(o, s, pl, kl, at)`
  - 217 `p2SnoCheck(o, st, ER, Wn)`

## `src/js/core/06k-plan3.js` (568 linjer)

Driftsplan 3: the plan is a ring and a gear (16.11.2026, docs/planer/driftsplan-3.md). Part 1 (DP3-1): the model and «find the plan».

- **1** Driftsplan 3: the plan is a ring and a gear (16.11.2026, docs/planer/driftsplan-3.md). Part 1 (DP3-1): the model and «find the plan».
  - 35 `plan3GearKey(rig)`
  - 56 `plan3JigAddOk(o)`
  - 66 `plan3Ring2Why(o, c)`
  - 78 `plan3Gear()`
  - 93 `plan3New(ring, rig, pick)`
- **100** the ring's water: points on a grid inside it where the gear can stand (sea, deep enough and not too deep, open by the rules).
  - 106 `plan3Band(gk)`
  - 109 `plan3Spots(o, gk0, band0)`
  - 129 `plan3Split(o)`
  - 144 `plan3Grown(o)`
  - 152 `plan3Places(o, spots)`
  - 167 `plan3JigPlaces(o, fields)`
- **175** the home: the place by the ring the crew sleep well at, and you when you are aboard, the nearest of them; a rorbu's night counts a
  - 177 `plan3HomeScore(c)`
  - 178 `plan3Home(o)`
  - 198 `plan3Rhythm(o)`
  - 208 `plan3Wx()`
  - 216 `plan3Roles()`
  - 225 `plan3RingWhy(o, spots)`
- **232** «find the plan»: the answers from the ring, the gear, the boat and the crew, into the v4 fields the engine reads. Pure but for the
  - 234 `plan3Derive(o, spots)`
  - 263 `plan3Tackle(o, free)`
  - 273 `plan3Target(o)`
  - 274 `plan3Apply(o)`
  - 282 `plan3Make(o, cb)`
- **292** the old plans when DRIFT3 is on (Jonas 16.11.2026: «Den slåes av og melding gies. Båten kjøres til nærmeste fiskemottak på
  - 296 `plan3Retire(o)`
- **321** DP3-2: the search with the echo sounder (16.11.2026, docs/planer/driftsplan-3.md chapter 3, «Søket med ekkoloddet»).
  - 331 `plan3Tier()`
  - 335 `plan3Reader()`
  - 347 `plan3Take(o, H)`
  - 361 `plan3Truth(p, H, take, den)`
  - 365 `plan3See(p, H, tier, take, den, ahead, mak)`
  - 371 `plan3Clean(a, b)`
  - 382 `plan3SokPrep(o, spots)`
  - 432 `plan3SokEnd0(o, tier)`
  - 435 `plan3SnoFits(o, q, at)`
  - 441 `plan3StrKm(o, q)`
  - 449 `plan3Heads(o, q, at)`
  - 461 `plan3Lay(o, q, at, segs, hs)`
  - 468 `plan3SokEst(o)`
  - 475 `plan3SokNeed(o, st)`
  - 490 `plan3Search(o, ids, H, opt)`
  - 519 `plan3SokEnd(o, tr, H)`
  - 533 `plan3JigWatch(o)`
  - 554 `plan3HaulWatch(o, H)`

## `src/js/core/06j-hopp.js` (201 linjer)

---------- Hopp over resten av ruta (HO1, steg 104; docs/planer/hopp.md, Jonas 12.11.2026) ----------

- **1** Hopp over resten av ruta (HO1, steg 104; docs/planer/hopp.md, Jonas 12.11.2026)
  - 23 `hopHoldOn()`
  - 25 `hopHoldOff()`
  - 27 `hopHeld(b)`
  - 30 `hopHoldFor(d)`
  - 32 `hopPrice(realMin)`
  - 38 `hopStop(pl)`
  - 45 `hopCatching()`
  - 48 `hopWait()`
  - 51 `hopCoverMax(paidMin)`
  - 52 `hopCovers(paidMin, realMin)`
  - 54 `hopMinWords(n)`
  - 56 `hopWhy()`
  - 80 `hopEven(M, B, s, e, t)`
  - 89 `hopBane(pl, b, t, iS, M)`
  - 108 `hopRun(paid)`
  - 145 `hopMatch(to)`
  - 151 `hopQuote(paid)`
  - 153 `hopSaved(real, en)`
  - 157 `hopFree(pl, iS)`
  - 164 `hopDo(q)`
  - 189 `hopGo(paid, maxMin)`

## `src/js/core/06e-anchor.js` (243 linjer)

Anchor (Jonas 08.10.2026: «alle båter skal ha mulighet til å ligge på anker … kai skal være standard … risiko forbundet med å

- **1** Anchor (Jonas 08.10.2026: «alle båter skal ha mulighet til å ligge på anker … kai skal være standard … risiko forbundet med å
  - 15 `anchorSpot(p, boatType)`
  - 24 `anchorLoad(W, hs, expo)`
  - 26 `anchorForecast(p, H, hours, spot)`
  - 33 `anchorAlarm(kind, n)`
  - 37 `anchorAwake()`
- **38** the current (Fysikk 4 F8a, 10.11.2026; docs/planer/fysikk-4-sjo-og-skrog.md F8): the stream through the sounds, the tide's own
  - 66 `stromNear(p)`
  - 68 `stromAt(q, p, dh)`
  - 76 `curCoastWay(p)`
  - 79 `stromSum(p, dh)`
  - 84 `curAt(p, H)`
  - 111 `curBoat(b, H)`
- **117** the ground tackle and how she lies to it
  - 123 `anchorGear(type)`
  - 129 `anchorReach(out, h, a)`
  - 137 `anchorForce(type, p, H)`
  - 147 `dropAnchor(auto)`
  - 163 `weighAnchor(silent)`
  - 170 `anchorUpIn()`
  - 175 `anchorSwing(H)`
  - 205 `anchorTick(H, W, hs)`
  - 234 `driftAnchorage(pid)`

## `src/js/core/07f-kar.js` (101 linjer)

the fish tubs (docs/planer/fiskekar-dekk.md, Jonas 04.11.2026)

- **1** the fish tubs (docs/planer/fiskekar-dekk.md, Jonas 04.11.2026)
  - 8 `karN(type, lv)`
  - 10 `karSteps(type)`
  - 16 `tubLoads(hold, n)`
- **30** packing a tub: where each fish lies (Jonas: «fisken gradvis fyller karret opp og ser realistisk ut, uten clipping»)
  - 47 `karIn(dims, y)`
  - 50 `inRR(x, z, hx, hz, r, g)`
  - 53 `fishCorners(x, z, yaw, L, b)`
  - 56 `fishFits(dims, x, y, z, yaw, L, b)`
  - 59 `tubPack(dims, spec, seed)`
  - 92 `karRefund()`

## `src/js/core/07-harbours.js` (827 linjer)

harbours: quays, berths and mooring

- **1** harbours: quays, berths and mooring
  - 27 `unitsAt(x, z)`
  - 36 `unitDredge(p, d)`
  - 50 `wallDepth(x, z, r)`
  - 58 `quayFoot(U, x, z)`
  - 59 `quayFace(pid, kind)`
- **90** the NPC boats' berths at the quays of the map data (part 4 of the coast-wide plan; the user's wish 03.10.2026: the quays made
  - 117 `siteWhy(type, pid, naust)`
  - 136 `sitePockE(s, x, z)`
  - 152 `siteReach(s, from)`
  - 159 `siteOut(s)`
  - 178 `depthOld(p)`
  - 180 `depthBed(p)`
  - 182 `depthNav(p)`
  - 187 `siteCandidates(x, z, span = 0)`
  - 190 `siteDredge(p, d)`
- **198** L1 (01.11.2026; Jonas: «Båtene skal benytte seg av de ekte kaiene vi har laget modeller av og som vi har plassert rundt om i
  - 206 `quayReal(f)`
  - 221 `faceReserved(f)`
  - 235 `quayFree(f)`
  - 253 `quayOut(f, a, L, all, wet)`
  - 273 `hullDry(p, hd, L, B)`
- **278** the player's berths are the player's (Autonav 2.0 behind #autonav2; Jonas' choice 1, 22.11.2026, steg 145)
  - 284 `berthKeep()`
  - 287 `berthBoxes(pid)`
  - 293 `berthKept(p, hd, L, B)`
  - 298 `npcBerths(group, p, boats, R = 0.6)`
  - 339 `apprClr(q)`
  - 340 `clearLine(a, b)`
  - 343 `quayLand(q)`
  - 344 `quayLandLine(a, b)`
  - 351 `quayLandLeg(a, b)`
  - 365 `approachPath(pt)`
  - 430 `exitWps(pt, to)`
  - 431 `entryWps(pt, from)`
  - 446 `berthPose(pid, type, kind = 'main')`
- **482** the way in to a berth and out of it (the user's list 04.10.2026: «legge til og fra kai uten å gå gjennom landmasse og
  - 492 `berthBlocked(p, m = 2, bk = 0)`
  - 499 `berthClear(a, b, m, bk = 0)`
  - 502 `berthPath(from, bp, mm)`
  - 506 `berthPath0(from, bp, mm)`
- **549** landing the catch
  - 572 `landFreeze()`
  - 578 `landPlan(type, kg, hold)`
  - 597 `landState(L, t)`
  - 606 `mottakOpen(H)`
  - 608 `mottakNext(H)`
  - 612 `mottakWhen(H, no, from)`
- **618** The queue at the plant (docs/planer/etter-tonys-test.md K1–K4, K6; Jonas 07.11.2026, V2 A and V3 A)
  - 632 `landSlots(pt)`
  - 633 `landQueueOn()`
  - 635 `landQueueAsk(force)`
  - 655 `landQueueGo()`
  - 662 `landQueueEnd()`
  - 668 `landLook(pts)`
  - 674 `startLanding(ops)`
  - 688 `landStart(pt, lp, kg, ops)`
  - 700 `finishLanding()`
  - 709 `iceChute(kg)`
- **711** the bunker quay: moving along the harbour and filling fuel
  - 724 `quayPos(b)`
  - 739 `portBusy(b)`
  - 740 `startShift(to, after)`
  - 750 `startFueling(ops)`
  - 763 `quayMinute()`
  - 780 `buyIce(kg, free)`
- **790** the tackle shop on the quay, in every harbour: hand jig, ice and halibut gear
  - 796 `shopBuy(k, kg, free)`

## `src/js/core/07c-naust.js` (327 linjer)

Father's naust by the home harbour, and the shop on the Finnsnes quay: where the 3D view sets them (05.10.2026)

- **1** Father's naust by the home harbour, and the shop on the Finnsnes quay: where the 3D view sets them (05.10.2026)
  - 17 `shoreSpot(cx, cz, r0, r1, o)`
  - 51 `naustClash(x, z, ux, uz, nx, nz, withBld)`
  - 69 `naustVecOk(cx, cz)`
  - 89 `naustWay(from, pid, lim = SITE_DRAFT + LEIA.minOver, site = null)`
  - 146 `naustFind(pid)`
  - 168 `siteFor(out, pid, at, memo)`
  - 182 `siteFine(s)`
  - 184 `siteLim(s, pid)`
  - 189 `naustWayOk(n, pid)`
  - 196 `sjoLate(pk)`
  - 205 `naustSite()`
  - 241 `naustFace(pid)`
  - 254 `shopNearFind(n)`
  - 260 `shopNear()`
  - 268 `naustTarget(pt, r)`
  - 275 `shopSite()`
- **279** the naust as a home (05.10.2026; Jonas chose it from the list, 4): set it to rights step by step
  - 293 `homeMoveWhy(pid)`
  - 295 `homeMoved(to)`
  - 305 `naustRom(has)`
  - 311 `naustRest(b)`
  - 313 `naustWhy(k)`
  - 321 `naustBuy(k)`

## `src/js/core/07d-rorbu.js` (104 linjer)

the rorbuer along the coast: a cheap bed ashore and a quay to lie at (05.10.2026)

- **1** the rorbuer along the coast: a cheap bed ashore and a quay to lie at (05.10.2026)
  - 32 `rorbuIn(x0, y0, x1, y1)`
  - 49 `rorbuSite(R)`
  - 74 `rorbuFace(pid)`
  - 82 `rorbuTarget(pt, r)`
  - 96 `rorbuSoon(p, r)`

## `src/js/core/07e-havn.js` (279 linjer)

A berth in the coast's harbours for the player's boats (Jonas 23.10.2026: «Båten burde som oftest ligge til en skikkelig kai

- **1** A berth in the coast's harbours for the player's boats (Jonas 23.10.2026: «Båten burde som oftest ligge til en skikkelig kai
  - 26 `isBerth(id)`
  - 28 `havnStore()`
  - 29 `havnPlace(id)`
  - 44 `havnTown(p)`
  - 56 `havnSide(p, T, force)`
  - 60 `havnName(p, side)`
  - 65 `havnLocal(t, hi)`
  - 81 `havnsNear(p, r)`
  - 92 `havnNm(H)`
  - 101 `havnTaken(H, vid)`
  - 115 `havnSlabs(cx, cz, R)`
  - 120 `havnOnSlab(S0, x, z)`
  - 126 `havnHullFree(p, hd, L, B, d, others, piers, slabs)`
  - 142 `havnBerths(H, type, vid, n)`
  - 181 `havnMoor(h)`
  - 184 `havnPlaceOf(H, b, type)`
  - 194 `havnPrune(keep)`
  - 201 `havnFace(pid)`
  - 203 `havnFind(p, r, type)`
  - 209 `havnTapNear(pt, r)`
  - 215 `havnOptions(p, r, type)`
- **220** held: the berth is the vessel's while she lies there, or while it is her plan's home (06g-plan2.js o.home)
  - 221 `havnHold(id)`
  - 225 `havnFree(id)`
  - 233 `havnMinute()`
  - 241 `havnBlocked(x, z, r)`
- **246** the server (D: «Serveren holder rede på hvem som ligger hvor»): what the others hold in a harbour, asked at most every two minutes;
  - 249 `havnCloud()`
  - 250 `havnAsk(hid)`
  - 259 `havnPut(id, s)`
  - 267 `havnRenew()`
  - 268 `havnDrop(id)`
  - 269 `havnMoved(id)`

## `src/js/core/08-lore.js` (67 linjer)

the old ways at sea: superstition as lore

- **1** the old ways at sea: superstition as lore
  - 21 `loreTeller()`
  - 23 `hearLore(id, from, no, en)`
  - 31 `loreDepart()`
  - 38 `loreTurnBack()`
  - 39 `loreWater()`
  - 40 `loreRename(nm)`
  - 41 `loreNewBoat(nm)`
  - 43 `loreHour()`
  - 55 `lorePub()`

## `src/js/core/09-tattoos.js` (43 linjer)

sailors' tattoos: rewards that come by themselves

- **1** sailors' tattoos: rewards that come by themselves
  - 20 `tatCounts()`
  - 28 `tatAdd(k, n)`
  - 29 `tatTripStart()`
  - 30 `tatTripEnd(pid)`
  - 36 `tatLanding(pid)`
  - 38 `checkTattoos()`

## `src/js/core/09b-records.js` (42 linjer)

Personal records: the biggest fish you have landed of each species (Jonas 09.10.2026: «Nå kjører vi kun på største fisk man har

- **1** Personal records: the biggest fish you have landed of each species (Jonas 09.10.2026: «Nå kjører vi kun på største fisk man har
  - 9 `recState()`
  - 19 `recPlace(p)`
  - 20 `recCatch(sp, kg, how)`

## `src/js/core/09c-seasons.js` (170 linjer)

the seasons as events (05.10.2026; Jonas chose it from the list of what makes people play on, 5)

- **1** the seasons as events (05.10.2026; Jonas chose it from the list of what makes people play on, 5)
- **46** the seasons as shared events (30.10.2026; docs/forslag.md A2, point 7 of docs/research/oppdrag-gap-analyse.md)
  - 72 `evIn(e, p)`
  - 75 `evAt(H, port, sps)`
  - 80 `evClose(e, y, top)`
  - 90 `seasonNow(H)`
  - 96 `seasonNext(H, n = 8)`
  - 106 `festDays(y)`
  - 113 `festField(y)`
  - 117 `festCatch(sp, kg)`
  - 123 `festBoard(y)`
  - 130 `seasonDay(H)`
  - 150 `seasonNews(day)`
  - 160 `seasonTalk(H)`
  - 162 `seasonGrid()`

## `src/js/core/09d-folk.js` (164 linjer)

the people on the quay (05.10.2026; Jonas chose it from the list of what makes people play on, 7)

- **1** the people on the quay (05.10.2026; Jonas chose it from the list of what makes people play on, 7)
  - 25 `folkState()`
  - 37 `folkPf(id)`
  - 39 `folkSold(id, kg)`
- **47** the plant's hands comment on the landing (Jonas 08.10.2026: «arbeiderne på fiskemottakene kommenterer fangsten vår med tekst over
  - 109 `plantLine(pt, ls, rnd)`
  - 131 `plantSay(pt, ls)`
  - 141 `folkShop()`
  - 148 `folkPort(H)`

## `src/js/core/09e-fartstid.js` (112 linjer)

Fartstid: years at sea, 0 to 40 (Jonas 07.10.2026; docs/engasjement.md, arbeidslista 1)

- **1** Fartstid: years at sea, 0 to 40 (Jonas 07.10.2026; docs/engasjement.md, arbeidslista 1)
  - 15 `fsNeed(n)`
  - 17 `fsOf(p)`
  - 23 `fsSeed()`
  - 27 `fsState()`
  - 28 `fsText(p, long)`
  - 32 `fsAdd(pts, aboard)`
  - 40 `fsYear(y)`
  - 49 `fsMinute()`
  - 56 `fsLand(total)`
  - 58 `fsRested(realMs)`
- **60** Your own skills (RANK1-a, docs/planer/rank1.md, Jonas 16.11.2026: «siden litt av storyen i spillet er at man arver en båt, så må
  - 77 `fsSkills()`
  - 92 `fsLearn(k, m = 1)`
  - 102 `fsSkillMinute(st)`
  - 107 `fsYearSkills(y)`
  - 110 `fsLvlText(p)`
  - 111 `fsXp(p)`

## `src/js/core/09f-merker.js` (250 linjer)

Merker: «Første uke på sjøen» and the long badges (Jonas 07.10.2026; docs/engasjement.md, arbeidslista 1.5 and 3)

- **1** Merker: «Første uke på sjøen» and the long badges (Jonas 07.10.2026; docs/engasjement.md, arbeidslista 1.5 and 3)
  - 25 `achVisits()`
  - 26 `achVisitPort(pid)`
  - 104 `achState()`
  - 120 `achAdd(k, n)`
  - 121 `achSale(total, sps)`
  - 122 `achCatch(sp, cls)`
  - 124 `achMinute()`
  - 135 `achTripEnd(bad)`
- **140** the gifts: what fits the player now, in three tiers (seven in ten common, two good, one rare), bigger in later chapters
  - 142 `achPool(scale)`
  - 166 `achDraw(key, scale)`
  - 180 `achOweScale(key, scale)`
  - 185 `achGive(key, scale, title)`
- **194** checking: each milestone in an open chapter, the chapters' own rewards, and the long badges
  - 196 `achCheck(quiet)`
  - 224 `achChapter(ch)`
  - 237 `achSeed()`
- **248** the first tow and the first repair are free (core/05-vessels.js rescue, hullRepair)
  - 249 `freeFirst(k)`

## `src/js/core/09g-turer.js` (1102 linjer)

Turoppdrag: missions from where the boat is (07.10.2026; docs/engasjement.md point 4)

- **1** Turoppdrag: missions from where the boat is (07.10.2026; docs/engasjement.md point 4)
  - 87 `turState()`
  - 94 `turReprice(T)`
  - 104 `turRebase(T)`
  - 119 `turV()`
  - 120 `turRange()`
  - 126 `turCap()`
  - 130 `turOwn()`
  - 141 `turRate()`
  - 143 `turWeek()`
  - 147 `turSlow()`
  - 149 `turFinal(m)`
  - 151 `turSpOk(sp)`
  - 155 `turForm()`
  - 172 `turTowHold(L)`
  - 173 `turClass(hGame)`
  - 178 `turFishH(kg, sp)`
  - 194 `turCan(a, b, hGame, back, fc = true)`
- **204** the quotas: what is left to land of a species (kg; Infinity where nothing limits it)
  - 210 `turRoom(sp, H)`
  - 211 `turRoomNo(sp, H)`
- **220** the offers
  - 221 `turPlants()`
  - 226 `turMe()`
  - 232 `turOrder(cand, me)`
  - 234 `turBest(o, cls, used, me = turMe()`
  - 241 `turBestAt(o, q, h, cls, me)`
  - 257 `turFrakt(o, cls, used, me = turMe()`
- **273** something happens under way
  - 276 `turEventRoll(m)`
  - 282 `turTipAt(m)`
  - 289 `turEventFire(m, b)`
- **308** the search: where does the species stand
  - 311 `turLeteSamples(c, sp, H)`
  - 319 `turLeteQs(c, sp, samples)`
  - 336 `turLete(o, cls, me = turMe()`
  - 359 `turLeteMinute(m, b)`
  - 373 `turLetePlace(p)`
  - 381 `turLeteAnswer(id, qi, opt)`
- **398** the people: who sends a mission, and what they remember
  - 403 `turManagerSays(m, n)`
  - 413 `turAsk(T = turState()`
- **427** the chain: three links for a manager who knows the boat (docs/planer/oppdrag-2.md K1, Jonas 30.10.2026 «Ja»)
  - 437 `turChainNext(prev)`
  - 458 `turChainEnd(m, ok)`
- **467** the first mission
  - 470 `turFirst(o)`
  - 485 `turFirstEnsure(T = turState()`
  - 496 `turGarn(o)`
  - 514 `turValue(L)`
  - 522 `turSlep(o, cls, fix = null)`
  - 544 `turSos(Q)`
  - 568 `turNpcs()`
  - 581 `turMinute()`
  - 611 `turStuck(T, b)`
  - 622 `turProveMinute(m, b)`
  - 647 `turSesong(o)`
  - 668 `turStages(m)`
  - 675 `turSesongStage(m)`
- **688** survey fishing for Havforskningsinstituttet
  - 695 `turProve(o, cls, fix = null)`
  - 725 `turProveFish(m)`
  - 738 `turProveDone(m)`
  - 745 `turEkkoSaw(m)`
- **753** a picture of a lighthouse for Kystposten
  - 763 `turLysNext(m, from)`
  - 766 `turFoto(o, cls, near = null, fix = null)`
  - 789 `turFotoAt()`
  - 792 `turFotoTake(m, seen, img)`
  - 812 `turMake()`
  - 838 `turEnsure(force)`
  - 859 `turWay()`
  - 866 `turDetour(m, way = turWay()`
  - 881 `turJulepost(board, ms = worldNow()`
- **888** taking, doing and finishing
  - 889 `turTake(id)`
  - 919 `turDrop(id)`
  - 924 `cargoJob(kg, no, en, out, tur)`
  - 925 `turLoad(m)`
  - 934 `turSpawn(m)`
  - 953 `turEnd(m, ok, why, how)`
  - 978 `turPayOut(m, from, no, en, part)`
  - 987 `turDock(pid)`
  - 1004 `turSale(pid, bySp)`
  - 1017 `turHauled(s)`
  - 1021 `turHour()`
  - 1045 `turWhat(m)`
- **1057** the trip as it starts: when it will be there, and a word from the crew (or the memory of Father, alone aboard)
  - 1071 `turSay(who, no, en, k)`
  - 1076 `turDepart()`
  - 1096 `turMechanic()`

## `src/js/core/09h-press.js` (295 linjer)

Kystposten: the coast's paper (07.10.2026)

- **1** Kystposten: the coast's paper (07.10.2026)
  - 23 `pressState()`
  - 26 `pressPut(kind, d, loc)`
- **37** the words
  - 41 `pressWho(it)`
  - 47 `pressStory(it)`
  - 153 `pressTop()`
  - 165 `pressBygde()`
  - 178 `pressLand(local)`
- **188** «Kvoteprisen denne uka» (KM5, steg 64): once a game week on the front page, the quota price (kpkAt in 03d-quota.js, the same
  - 191 `pressKvote()`
- **207** the market: a record price, the highest in a year (Jonas 07.10.2026: «Ta rekordpriser»)
  - 212 `pressIx(sp, d)`
  - 213 `pressHigh(sp, d)`
  - 214 `pressRecords(d)`
  - 215 `pressPrice(sp, d)`
  - 230 `pressDay(H)`
- **234** the year's first skrei: the first cod landing north of Stad (62° N) after the skrei season begins (09c-seasons.js), from the
  - 236 `pressSkreiH(y)`
  - 238 `pressSkrei()`
  - 249 `pressJul()`
  - 266 `pressList(local)`
  - 293 `pressUnread()`
  - 294 `pressSeen()`

## `src/js/core/09i-look.js` (138 linjer)

looks: how the people of the game look (Jonas 10.10.2026: character customisation, and the crew in the same clothes so nobody looks alike)

- **1** looks: how the people of the game look (Jonas 10.10.2026: character customisation, and the crew in the same clothes so nobody looks alike)
  - 32 `lookDefault()`
  - 34 `lookClean(l)`
  - 46 `lookKit(l)`
  - 62 `nisseHat()`
- **78** the crew's looks: drawn from the id, by age and sex
  - 79 `lookHash(s)`
  - 80 `lookRng(seed)`
  - 81 `lookPick(r, pairs)`
  - 83 `lookFromSeed(seed, sex, age, job)`
  - 103 `lookAllCrew()`
  - 105 `lookOf(c)`
  - 120 `leadAboard()`
  - 126 `lookQuay(id, i)`
  - 133 `lookFromKey(s)`

## `src/js/core/09j-kystvakt.js` (404 linjer)

Kystvakta: the inspection at the quay or on the field (Oppdrag 2 V1, 30.10.2026; docs/planer/oppdrag-2.md, docs/systemer/kvoter-og-regler.md 5.30)

- **1** Kystvakta: the inspection at the quay or on the field (Oppdrag 2 V1, 30.10.2026; docs/planer/oppdrag-2.md, docs/systemer/kvoter-og-regler.md 5.30)
- **18** the check at sea aboard an ocean vessel (H2e of docs/planer/havsteget-h2-autoline.md, 06.11.2026): the inspectors come over by the
  - 27 `kvRib(min)`
  - 36 `kvSampleFish(g, sp, w, p)`
  - 40 `kvHaulKeep(g, s)`
  - 49 `kvMix(ms, p, gear, most)`
  - 66 `kvAlong(a, b)`
  - 72 `kvMarks(s)`
  - 73 `kvHavCheck(b, sets, H, len, add, most)`
- **112** (H3e of docs/planer/havsteget-h3-snokrabbe.md, 10.11.2026) the check at sea aboard the snow crab vessel. Beside the position along
  - 126 `kvSnoCheck(b, ss, H, add)`
  - 163 `kvState()`
  - 166 `kvReady()`
  - 176 `kvHour()`
  - 184 `kvArrive()`
  - 197 `kvOff(bB, sh, where)`
  - 205 `kvPose(b)`
  - 225 `kvSide(b)`
  - 226 `kvMinute()`
  - 239 `kvNpcs(H)`
  - 245 `kvSums(sets, inside)`
  - 247 `kvMostSp(sets)`
  - 252 `kvCheck(b)`
  - 253 `kvCheckNo(b)`
  - 296 `kvWhat(r)`
  - 308 `kvWhatHav(r)`
  - 322 `kvWhatSno(r)`
  - 341 `kvFinish()`
- **360** Norway's rules for the gear (asked by 10-gear.js: brfClosed, setNei, tend)
  - 363 `brfClosedNo(p, H)`
  - 364 `setNeiNo(x, p)`
  - 374 `roktNo(s, a, mid)`

## `src/js/core/10-gear.js` (1428 linjer)

passive gear: nets, line and pots that stand in the sea while the boat is away

- **1** passive gear: nets, line and pots that stand in the sea while the boat is away
  - 23 `autoL(pg)`
  - 35 `autoRoom()`
  - 67 `lepBait(n, want, pg = S.pgear)`
  - 70 `lepChoices(pg = S.pgear)`
  - 76 `lepBaitUse(s)`
  - 99 `lepCap(type = S.boat && S.boat.type)`
  - 126 `brfClosed(p, H)`
- **146** how long the gear stands (the numbers were written into soakHour and haulUnit until FG1, 29.11.2026; named here so the
  - 179 `soakFreshOf(kind, age, soak, sst)`
  - 183 `soakCurve(kind, hours)`
  - 187 `soakBest(kind)`
  - 239 `hummerReg()`
  - 257 `lepAgree()`
  - 273 `kingArea(p)`
  - 279 `newPGear()`
- **280** bait (the user's list 04.10.2026): five kinds, each good for its own. Krabbe is the cheapest and fair on everything; reke is for
  - 305 `baitOwnRoom(sp)`
  - 314 `jigTake(sp, H, tackle)`
  - 321 `baitMixF(w, sp)`
  - 323 `baitOf(pg)`
  - 325 `btOf(L0)`
  - 327 `baitPick(pg, kg)`
  - 331 `baitFromHold(sp, kg)`
  - 346 `setLog(s, no, en, k)`
  - 347 `mySets(vid)`
  - 350 `hasHauler(kind)`
  - 355 `haulerX(kind, eq = S.equip, type)`
  - 356 `setterX(kind, eq = S.equip, type)`
- **361** the rig: a boat is rigged for one kind of fishing at a time. Jigging needs a hand jig or reels; line and pots
  - 367 `rigGuess()`
  - 373 `rigOf()`
  - 382 `handGear(kind, type = S.boat && S.boat.type)`
  - 385 `rigNoRoom(kind, type = S.boat && S.boat.type)`
  - 386 `rigHas(r)`
  - 389 `rigWrong(kind)`
  - 391 `haulerNoFit(kind)`
  - 401 `rigBlock(r)`
  - 413 `rigSet(r)`
- **415** what the vessel owns: aboard, ashore (baiting, mending) and in the sea
  - 416 `ownedUnits(kind)`
  - 423 `gearRoom(kind)`
- **425** buying (in port)
  - 429 `equipCount(k)`
  - 430 `buyGate(what, spec, lv)`
  - 460 `tierGate(k, lv)`
  - 481 `jigTierBack(type, n0, lv)`
  - 491 `jigAshore(type, n0, lv)`
  - 496 `tierBuy(k, lv)`
  - 506 `buyGear(what, spec, n)`
  - 543 `joinNets(id1, id2)`
  - 544 `splitNets(id, n)`
- **546** rules for setting at a place
  - 548 `segDist(p, a, b)`
  - 549 `nearSet(p, km)`
  - 553 `fjordUse(sets, H)`
  - 564 `gearRules(kind, spec, p, hdg, dir)`
  - 605 `setNei(x, p)`
  - 606 `tend(s, a, mid)`
  - 608 `setGeom(p, hdg, km, dMin = 5)`
  - 615 `setGeomExact(p, hdg, km, dMin = 5)`
- **617** the work at sea: status stays 'fishing' with b.gop, so deck work, rest rules, auto-return and the tub pause work as before
  - 618 `gopUnitMin(g, H, hs)`
  - 646 `startSet(kind, spec, fishAfter, hdg, dir)`
  - 672 `startHaul(sid, reset, fishAfter)`
  - 691 `endLines(op, kind, d)`
  - 694 `thiefOf(s)`
  - 704 `haulSlow(g)`
  - 709 `gearOpMinute(H, W, hs)`
  - 739 `finishSet(g, H)`
  - 762 `gopEnd(g)`
  - 764 `gopAfter(b = S.boat)`
  - 768 `gearUnset(s, n)`
  - 793 `gopAbort(why)`
  - 833 `gearBack(s, n, cond, W)`
  - 842 `wearNets(s, g)`
  - 851 `haulUnit(g, H, SL)`
  - 872 `haulRest(g, s)`
  - 879 `haulWaits(g)`
  - 881 `landFish(sp, kg, key, mesh, p, H, hook, fresh, g)`
  - 903 `landLep(kg, p, H, g)`
  - 920 `netLen(w)`
  - 921 `retain(sp, key, mesh, w)`
  - 928 `sampleSel(sp, key, mesh, p, H)`
  - 931 `landCrabs(g, n, kg)`
  - 945 `haulLast(g, s, H)`
  - 951 `haulFair(s, g)`
  - 953 `haulRecord(g, s, final)`
  - 966 `finishHaul(g, H)`
- **1007** a station on a route or the standing plan: haul what stands here and set it again, or set new gear if nothing stands here.
  - 1013 `cycleNet(nets, want, n)`
  - 1015 `cycleSpec(kind, want, n, q)`
  - 1032 `gearCycle(w, fishAfter)`
  - 1051 `opsGearNeeds(o)`
  - 1061 `opsGearAfter()`
  - 1068 `setPts(s)`
- **1070** in the sea, every hour: catch, losses, weather and deadlines (company level)
  - 1071 `soakHour(s, H)`
  - 1141 `potsOver(type = S.boat && S.boat.type, pg = S.pgear, sets = mySets()`
  - 1145 `lepOver(type = S.boat && S.boat.type, pg = S.pgear, sets = mySets()`
  - 1146 `lepUnfit()`
  - 1150 `potsUnfit()`
  - 1173 `gearHour(H)`
- **1213** gear that drifts (steg 183, R3 of docs/planer/radar.md)
  - 1224 `gearDriftStep(a, b, W, wd, c, h, land, gs)`
  - 1231 `gearAdrift(s, kr)`
  - 1239 `gearDriftHour(s, H, land)`
  - 1252 `gearFound(s, k)`
  - 1266 `reportLost(sid)`
  - 1274 `netMended(l)`
- **1275** in port: baiting at the shed or by the crew, mending by the crew or at the net loft in Finnsnes
  - 1281 `egnOrder(lk, n, bait)`
  - 1295 `egnHands()`
  - 1307 `egnOut(L, lk)`
  - 1315 `egnTrimBare(L, lk, skip)`
  - 1323 `egnTake(L, lk, n)`
  - 1329 `egnDeckBare(L0)`
  - 1335 `egnSelf(lk, n, bait, own)`
  - 1358 `stripSelf(lk, bait, n, then)`
  - 1372 `mendSelf(nid)`
  - 1383 `botOrder(nid)`
  - 1394 `gearJob(j)`
  - 1409 `gearJobCancel(j)`
  - 1417 `shoreTick()`

## `src/js/core/10b-gearcare.js` (277 linjer)

gear care: wear, mending, hooks, jig tackle, and the tackle shop's service and buy-back (Jonas 08.10.2026)

- **1** gear care: wear, mending, hooks, jig tackle, and the tackle shop's service and buy-back (Jonas 08.10.2026)
  - 22 `careInit(pg)`
  - 34 `careHands(g)`
- **36** the catch factors of worn gear
  - 39 `jigKind()`
  - 40 `jigQ()`
  - 42 `jigWear()`
  - 44 `jigKr(k)`
  - 47 `jigSetsKr(pg = S.pgear, b = S.boat)`
- **50** wear in one haul (what the string looks like when it comes back): used by finishHaul and a stopped haul
  - 51 `wearOf(s, g)`
  - 66 `careBack(s, n, W)`
- **75** buying (the tackle shop): hooks in packs and spare jig sets
  - 76 `careBuy(what, spec, n)`
- **89** the autoline's hooks changed aboard (H2b of docs/planer/havsteget-h2-autoline.md, 05.11.2026; HI report 2024-11: about 5 % of the
  - 97 `autoFixHour()`
  - 101 `autoFixSpend()`
- **114** the crew's work in port (and the shop's, in half the time for a fee): hooks, line, pots, jig tackle, nets
  - 115 `hooksNeed(lk)`
  - 120 `seaWork()`
  - 124 `careWhy()`
  - 125 `careShopWhy()`
  - 128 `careQuote(what, key, shop)`
  - 141 `careGate(shop)`
  - 143 `careQueue(j, fee)`
  - 144 `hooksJob(lk, shop)`
  - 154 `lineFix(lk, shop)`
  - 162 `potFix(shop)`
  - 171 `netShop(nid)`
  - 181 `jigJob(k)`
  - 190 `jigChoose(k)`
  - 194 `careJobDone(j)`
  - 203 `careJobCancel(j)`
- **211** the shop buys gear back: a quarter of the new price times the condition (never above it)
  - 212 `sellValue(what, key, n)`
  - 223 `sellGear(what, key, n)`
- **237** upkeep by the crew when the boat lies in port with nothing else to do: once an hour, one job at a time, from what is in the store
  - 239 `careTick()`
- **262** what the crew says about the gear (Jonas 09.10.2026: «Tidvis kan mannskapet komme med kommentarer tilknyttet dette som feks å kommentere
  - 265 `gearTalk()`

## `src/js/core/10c-pick.js` (62 linjer)

Bestilt til henting (M2 in docs/planer/butikker-og-sponsorer.md, 10.2b, V12 A; Jonas 30.10.2026)

- **1** Bestilt til henting (M2 in docs/planer/butikker-og-sponsorer.md, 10.2b, V12 A; Jonas 30.10.2026)
  - 11 `pickState()`
  - 13 `pickKr(o)`
  - 28 `pickName(o)`
  - 46 `pickAdd(port, w, k, s, n)`
  - 59 `pickDrop(id)`

## `src/js/core/10d-snokrabbe.js` (192 linjer)

the snow crab (H3a of docs/planer/havsteget-h3-snokrabbe.md, 06.11.2026)

- **1** the snow crab (H3a of docs/planer/havsteget-h3-snokrabbe.md, 06.11.2026)
- **59** the drift ice over the strings (H3c, V3 B; Jonas 06.11.2026). Sources, read 06.11.2026 unless said: HI 2023-51 (Humborstad et al.):
  - 77 `snoIceOf(a, b, H)`
  - 80 `snoIceHour(s, H)`
  - 98 `snoField()`
  - 119 `snoArea(p, H)`
  - 128 `snoW(cw, soft)`
  - 129 `snoCrab(m)`
  - 138 `snoPts(s)`
  - 141 `snoSoak(s, H)`
  - 156 `landSno(g, n)`
  - 171 `snoHaulDone(g, s)`
  - 181 `snoSoftAt(p)`
  - 186 `snoTend(s, a, mid)`

## `src/js/core/10e-krabbefabrikk.js` (127 linjer)

the snow crab aboard: the factory for the clusters and the live crab in the tanks (H3b of docs/planer/havsteget-h3-snokrabbe.md,

- **1** the snow crab aboard: the factory for the clusters and the live crab in the tanks (H3b of docs/planer/havsteget-h3-snokrabbe.md,
  - 37 `snoUh(H)`
- **40** live or frozen, a choice for the trip (S.boat.snoMode: 'frys', the default, or 'lev'); only a vessel with tanks can go live
  - 43 `snoSetMode(m)`
- **49** the tanks
  - 61 `snoDayF(x, H, rho, T, flow)`
  - 65 `snoDeadLot(hr, ti)`
  - 68 `snoTankHour(H)`
- **76** the stowing of a crab the sorting kept (landSno, 10d-snokrabbe.js): the dead to the freezer round, a live trip's crab into the
  - 78 `snoStow(c, k)`
- **86** the prices (kr/kg round weight). SNOP: the clusters (SPECIES pm) and the live crab (pmL) by month are the landing notes' (beløp for
  - 97 `snoPrice(port, x, H)`
- **102** the quota at a landing (landConf and sell, ui/08-actions.js): the live crab first on the extra quota (J-237-2025 § 4: «til
  - 105 `snoLandQ(H, q)`
- **111** the landing of the live crab: pumped from the tanks into tubs on deck and lifted ashore with the crane, KARLV.kg of crab a tub and a
- **115** the trip of a snow crab vessel (tripLeft, 04-crew.js): the bait for the pots at the trip's pace (a pot baited at each setting, half
  - 118 `snoTrip(R, b, d)`

## `src/js/core/10f-trawl.js` (347 linjer)

THE BOTTOM TRAWL (H4a of docs/planer/havsteget-h4-tral.md, steg 32a, 23.12.2026)

- **1** THE BOTTOM TRAWL (H4a of docs/planer/havsteget-h4-tral.md, steg 32a, 23.12.2026)
- **8** THE LAW OF A PLACE
  - 51 `trlIn(k, ll, p)`
  - 58 `trlReef(p, gear)`
  - 60 `trlReefKm(p, far = 30)`
  - 64 `trlSna(p, H)`
  - 72 `trwRules(q, c, add)`
- **87** THE FISH ON THE GROUNDS
  - 97 `trwTab()`
  - 123 `trwPlace(p, H)`
  - 125 `trwRate(sp, P, H)`
  - 133 `trwMain(p, H)`
  - 135 `trwSize(sp, p, H)`
  - 141 `trwFish(Z, r)`
- **143** THE TOW
  - 156 `trwMin(k, st)`
  - 158 `trwLeft(k)`
  - 165 `trwCheck(a, b, q = {})`
  - 192 `trwBad(p, H, hd)`
  - 200 `trwReady(any)`
  - 213 `trwStart(to, o = {})`
  - 226 `trwDev(nm = 12, deg)`
  - 230 `trwTake(k, H, p, min)`
  - 241 `trwMinute(H, W, hs)`
  - 278 `trwHaul(why = 'hal', r)`
  - 287 `trwFree()`
  - 293 `trwBag(k, H)`
  - 302 `trwLand(k, H, F)`
  - 310 `trwUnder(k, H)`
  - 312 `trwEnd(k, H)`
  - 330 `trwDone()`
  - 332 `trwAbort(why)`
  - 340 `trwWatch(b = S.boat)`

## `src/js/core/10g-snurrevad.js` (263 linjer)

DANISH SEINE (snurrevad), docs/planer/snurrevad.md: SN1 THE RING (steg 278, 22.12.2026) and SN2 THE CAST (steg 279, 23.12.2026)

- **1** DANISH SEINE (snurrevad), docs/planer/snurrevad.md: SN1 THE RING (steg 278, 22.12.2026) and SN2 THE CAST (steg 279, 23.12.2026)
  - 23 `snvRopeMax(p, q)`
  - 24 `snvRopeMaxNo(p, q)`
  - 26 `snvRing(p, h, rope)`
  - 31 `snvPlace(p, h, q)`
  - 37 `snvBottom(ring)`
  - 53 `snvGearNear(ring, H)`
  - 59 `snvBoatNear(a, c, H)`
  - 65 `snvCheck(ring, q)`
- **83** THE CAST (SN2). S.boat.kast is a cast under way: a state of its own on the boat, not b.gop, whose readers look its kind up in GEAR:
  - 115 `snvMin(k, st)`
  - 122 `snvLeft(k)`
  - 124 `snvAt(k)`
  - 129 `snvPts(R)`
  - 132 `snvSkill()`
  - 137 `snvDay(sp, p, H)`
  - 140 `snvCatch(R, H, o = {})`
  - 152 `snvRetain(sp, w)`
  - 153 `snvSample(sp, p, H)`
  - 157 `snvMay(ring, q)`
  - 162 `snvStart(h, o = {})`
  - 180 `snvDev(deg)`
  - 182 `snvMinute(H, W, hs)`
  - 198 `snvTeam(H, hs)`
  - 202 `snvBag(k, H)`
  - 217 `snvLand(k, H, F)`
  - 231 `snvAboard(sp, w, q, n, ti, how = 'snurrevad')`
  - 237 `snvEnd(k, H)`
  - 251 `snvDone()`
  - 253 `snvAbort(why)`
  - 262 `snvStill(b = S.boat)`

## `src/js/core/09k-market.js` (436 linjer)

Kystmegleren: boat sales between players (B1–B8 in docs/planer/etter-tonys-test.md; Jonas 07.11.2026, V4 A, V5 A, V6 A)

- **1** Kystmegleren: boat sales between players (B1–B8 in docs/planer/etter-tonys-test.md; Jonas 07.11.2026, V4 A, V5 A, V6 A)
  - 14 `mktState()`
  - 21 `mbYardNear(pos, type)`
  - 23 `mbBounds(value)`
  - 24 `mbPriceWhy(value, start, buynow)`
  - 39 `mbLicSold(lic)`
  - 44 `mbValue(v)`
  - 45 `mbOpsOn(v)`
  - 48 `mbWhy(v)`
  - 65 `mbPack(v, yard)`
  - 75 `mbCond(P)`
  - 78 `mbUnpack(P, port)`
  - 96 `mbLock(v, r, o, yard)`
- **102** KM4 (docs/planer/kvotemarkedet.md kap. 4.4; Jonas 07.11.2026, V2 A: the seller chooses whether the right follows the boat, taking
  - 112 `mbMoveWhy(src, to, H)`
  - 128 `mbMoveLen(src, to, H)`
  - 138 `mbMove(src, to, H)`
  - 172 `mbBuyWhy(L, kr0)`
  - 181 `mbWishHits(list)`
- **183** the quick sale (B4): to the broker for 90 % of her value, at once, from anywhere she lies in port; the loans are paid first
  - 184 `mbQuickWhy(v)`
  - 191 `mbDrop(v)`
  - 199 `mbQuickSell(vid)`
- **209** the structure quota from a boat of your own (10.12.2026; a player on Discord: «Er det mulig å kjøpe båt med hjemmel, selge den nye
  - 219 `mbStructWhy(src, to, H)`
  - 233 `mbStructSale(v)`
  - 234 `mbStructAdd(v, H)`
  - 237 `mbStruct(src, to, H)`
  - 251 `mbTwo(va, vb, H)`
- **256** the quota market in the save (KM3 of docs/planer/kvotemarkedet.md; the goods and the rules are core/03i-kvotemarked.js, the server
  - 260 `kmState()`
  - 265 `kmKey(src)`
  - 271 `kmSrcOf(key, item)`
  - 281 `kmPutWhy(src, H)`
  - 293 `kmLock(src, r, o, key)`
  - 300 `kmUnlock(key, lid)`
  - 310 `mbKm(r, d, k, M)`
- **354** the ledger (broker_pending): every krone bound, given back or paid, every boat handed over, applied once (S.mkt.mb.done keeps
  - 358 `mbApply(rows)`
- **410** delivery (10.2b «Få henne levert»): a skipper from the yard sails a boat of yours that nobody is aboard to the port you choose, for
  - 414 `mktDelWhy(v, to)`
  - 415 `mktDeliver(vid, to)`
  - 422 `mktYardFix()`
  - 427 `mktHour(H)`

## `src/js/core/09l-sponsor.js` (72 linjer)

Sponsorer (M6 in docs/planer/butikker-og-sponsorer.md 4 and 5; CLAUDE.md: a real name, logo or product only with a written

- **1** Sponsorer (M6 in docs/planer/butikker-og-sponsorer.md 4 and 5; CLAUDE.md: a real name, logo or product only with a written
  - 9 `spSet(rows)`
  - 16 `spOf(kind, target)`
  - 18 `spSponsors()`
  - 20 `spUrl(site)`
- **21** a partner's paint design (M8 F5, steg 44 11.11.2026): a placement 'look' on 'paint' is a whole paint for the boat, free, marked
  - 29 `spPaintLiv(r, type)`
  - 48 `spWorn(L)`
  - 50 `spPaintIn(s)`
  - 56 `spPaintLogo(r)`

## `src/js/core/09m-kystkart.js` (38 linjer)

Kystkartet: the collection for the whole coast (docs/planer/oppdrag-2.md K2, docs/engasjement.md arbeidslista 7)

- **1** Kystkartet: the collection for the whole coast (docs/planer/oppdrag-2.md K2, docs/engasjement.md arbeidslista 7)
  - 9 `kkState()`
  - 18 `kkHomAt(p)`
  - 20 `kkFish(p)`
  - 21 `kkMarks(K)`
  - 23 `kkFyr(fi)`
  - 26 `kkPlantsHad()`
  - 31 `kkCount()`
  - 37 `kkMinute()`

## `src/js/core/09n-ukas.js` (41 linjer)

Ukas fangst: the Sunday card (docs/planer/oppdrag-2.md U1, docs/engasjement.md arbeidslista 6; Jonas 30.10.2026: «10. Ja.»)

- **1** Ukas fangst: the Sunday card (docs/planer/oppdrag-2.md U1, docs/engasjement.md arbeidslista 6; Jonas 30.10.2026: «10. Ja.»)
  - 10 `ukeState()`
  - 12 `ukeBig(sp, kg)`
  - 15 `ukeSum(w)`
  - 34 `ukeDue()`
  - 40 `ukeLast()`

## `src/js/core/09o-kapplop.js` (405 linjer)

Kappløpet Lindesnes–Nordkapp, the core (KL1, steg 116a; docs/planer/kapplop.md, Jonas 12.11.2026)

- **1** Kappløpet Lindesnes–Nordkapp, the core (KL1, steg 116a; docs/planer/kapplop.md, Jonas 12.11.2026)
  - 69 `lopState()`
  - 71 `lopCls(V)`
  - 80 `lopLastSun(y, m)`
  - 81 `lopOslo(ms)`
  - 84 `lopWeek(ms)`
  - 96 `lopMinH(nm, vmax, trim)`
  - 100 `lopVcap(type)`
  - 111 `lopLegEnd(r, pid, p)`
  - 113 `lopOutCap(o)`
  - 120 `lopLegPut(run, j)`
  - 132 `lopTime(run, now)`
  - 141 `lopOn(vid)`
  - 144 `lopCpOf(pid)`
  - 149 `lopWhyNot()`
  - 158 `lopStart()`
  - 169 `lopEnd(how)`
  - 193 `lopHm(min)`
  - 196 `lopDepart()`
  - 205 `lopDock(pid)`
  - 224 `lopCross(a, c, vmax)`
  - 229 `lopSosNow()`
  - 245 `lopSosEnd(r, t, p)`
  - 255 `lopMinute()`
  - 291 `lopTick()`
- **299** the tasks on the way (KL1b, steg 116b; kapplop.md «Oppgavene underveis (x-faktoren)», V5 B)
  - 311 `lopSurp(j, cls, wk)`
  - 313 `lopKind(spec, V)`
  - 319 `lopLys(m, H, hTot)`
  - 325 `lopLysDrop(m, say = true)`
  - 328 `lopTaskWhat(m)`
  - 338 `lopTasks()`
  - 340 `lopMake(run, j, role, spec)`
  - 363 `lopLegTasks(run, j)`
  - 377 `lopLoad(m)`
  - 379 `lopTaskEnd(m, ok, how)`
  - 399 `lopLegClose(r, j)`

## `src/js/core/09q-poker.js` (172 linjer)

The pub's poker, the engine (Puben 2 P3, steg 194; docs/planer/puben-2.md, Jonas 02.12.2026 V1 C «Alle, spillkroner», V2 B «Ingen tak»)

- **1** The pub's poker, the engine (Puben 2 P3, steg 194; docs/planer/puben-2.md, Jonas 02.12.2026 V1 C «Alle, spillkroner», V2 B «Ingen tak»)
- **18** the ranking: the best five of five to seven cards as one number, higher better
- **44** the deck
- **46** the pots: what each put in (folded or not) as a main pot and side pots, each with the seats that can win it
- **55** a hand
- **130** the strength of a hand: the share it wins against n hands not seen, on the cards still to come
- **142** the NPCs

## `src/js/core/09r-lag.js` (225 linjer)

---------- Fiskarlag 2, FL3: the agreements between a lag and the fish plants (steg 200; docs/planer/fiskarlag-2.md; Jonas 07.12.2026:

- **1** Fiskarlag 2, FL3: the agreements between a lag and the fish plants (steg 200; docs/planer/fiskarlag-2.md; Jonas 07.12.2026:
  - 31 `lagMonths(gh)`
  - 42 `lagTilbud(port, w, months, lvl)`
- **53** FL6: the lag's standing with each plant, and «Fast leverandør» (steg 204; supabase/migrations/20261208060000_lag2_rep.sql
  - 71 `lagFast(rows)`
- **76** FL4: the lag's week (steg 201; supabase/migrations/20261207235000_lag2_uke.sql has the same numbers, lag2_uke_pts,
- **91** FL5: the league of the lags (steg 203; supabase/migrations/20261208030000_lag2_liga.sql has the same numbers, lag2_liga_pts,
  - 110 `lagLigaFlytt(rows, nd)`
- **115** FL5: the lag's records (steg 203; supabase/migrations/20261208050000_lag2_rec.sql lag2_rec_cap has the same ceilings, and
  - 122 `lagRecCap(sp)`
- **126** FL7: «Be laget» (steg 205; supabase/migrations/20261208070000_lag2_help.sql has the same numbers, lag2_help_qty,
  - 139 `lagHelpState()`
  - 142 `lagHelpHave(kind)`
  - 149 `lagHelpMove(kind, sub, dir)`
  - 156 `lagHelpGot(rows)`
  - 160 `lagHelpPut()`
- **172** FL8: fadder and recruitment (steg 206; supabase/migrations/20261208080000_lag2_fadder.sql has the same numbers, lag2_fad_max,
  - 181 `lagFadState()`
  - 186 `lagFadCh(d)`
  - 196 `lagFadHave()`
  - 197 `lagFadMove(sub, dir)`
- **204** the rest of FL4b: the lag's quotas (steg 209; supabase/migrations/20261208100000_lag2_kvote.sql; Jonas 08.12.2026:
  - 210 `lagKvRows(H)`
  - 220 `lagKvFull(sp, H)`
  - 224 `lagKvState()`

## `src/js/core/11-route.js` (840 linjer)

---------- Autonav (once «Følg leia»): a route along the fairway ----------

- **1** Autonav (once «Følg leia»): a route along the fairway
  - 46 `leiaTideCredit(a, b)`
  - 60 `leiaIceSet(a, b)`
  - 68 `leiaIceLeg(p, q)`
  - 82 `legLandIn(p, q, L, s0, s1)`
  - 89 `legNearPt(pt, z)`
  - 101 `legRunsWalk(W, ms)`
  - 112 `legRunsW(p, q, z)`
  - 114 `legRuns(p, q, z)`
  - 125 `legRunsAsync(p, q, z)`
  - 127 `legIdx(runs, L, n, last)`
  - 137 `leiaGrid(x0, y0, x1, y1, c, mask)`
  - 144 `leiaRocks(G)`
  - 153 `leiaShore(G, p)`
  - 163 `leiaCost(G, v, sd)`
  - 184 `leiaNearCell(G, p, sd, km = 1, free)`
  - 191 `leiaHeap()`
  - 206 `leiaPut(q)`
  - 210 `leiaDrive(it, run)`
  - 223 `leiaSlice(st, t0, at)`
  - 252 `leiaSearch(G, s, t, sd, st)`
  - 277 `leiaFind(from, to, sd, st, near)`
  - 328 `leiaFind1(from, to, sd, st, pad, c0)`
  - 349 `leiaCorridor(pp, R, c, sd, st)`
  - 366 `leiaCorridor1(pp, bb, R, c, sd, st, first, last)`
  - 370 `leiaHarbourClr(pt, ports)`
  - 376 `leiaPortsBy(p, q)`
  - 380 `leiaLegOk(p, q, sd, margin)`
  - 411 `leiaLegOkL(p, q, sd, margin, tick)`
  - 419 `legSliver(p, q, L, hp, hq, runs)`
  - 446 `leiaLegFail(p, q, tick, endP, endQ, strict)`
  - 451 `rockOnLeg(a, b, r)`
  - 500 `leiaMend(P, sd, st, strict)`
  - 522 `leiaStraighten(P, sd, margin, st)`
  - 559 `leiaPull(P, sd, st)`
  - 566 `leiaRoute(a, b, aPort, bPort, opt)`
  - 620 `leiaLaneMend(a, wps, aPort, bPort)`
  - 670 `leiaSplit(a, b, aPort, bPort, opt, r0)`
  - 676 `leiaLane(p, goal, km)`
  - 707 `leiaPocket(p, sd)`
  - 724 `leiaPocketOut(e, sd, st)`
  - 839 `leiaRoute0(a, b, aPort, bPort, pocket, opt0)`

## `src/js/core/11b-obstacles.js` (557 linjer)

WHAT A ROUTE MUST NOT SAIL THROUGH (Jonas 05.10.2026: «autoruter aldri skal gå gjennom 3d elementer eller landmasse», along

- **1** WHAT A ROUTE MUST NOT SAIL THROUGH (Jonas 05.10.2026: «autoruter aldri skal gå gjennom 3d elementer eller landmasse», along
  - 27 `obsDetourAny(a, b)`
  - 30 `obsBridge(br)`
  - 62 `deckAt(L, x, z)`
  - 68 `obsIndex()`
- **106** WHAT IS FIXED IN THE SEA AT A POINT (the autonav routine, 18.11.2026, docs/planer/autonav-null-treff.md, pattern 1)
  - 130 `portZones()`
  - 142 `inPortZone(x, z)`
  - 150 `vecGone(t)`
  - 162 `vecGoneSlab(G, P)`
  - 164 `vecDrawn(t)`
  - 178 `fixIndex()`
  - 202 `fixNear(x, z, R = 0)`
  - 210 `fixBoats(x, z)`
  - 228 `fixDist(o, x, z)`
  - 241 `fixBridgeD(x, z, cap)`
  - 248 `fixBlocked(x, z, m, boats)`
- **254** the way through a harbour among the piers: the line's last few hundred metres in to a harbour and first out of it
  - 263 `fixLegOk(a, b, m)`
  - 277 `fixWay(a, b, ms, ok)`
  - 281 `fixWay0(a, b, ms, ok)`
  - 335 `fixCornersOk(W, L, B)`
  - 345 `obsDist(o, ax, az, bx, bz)`
  - 364 `obsCounts(o, air)`
  - 371 `obsNearEnd(o)`
  - 373 `obsSegHit(a, b, clr)`
  - 398 `obsRock(a, b)`
  - 404 `obsSafe(a, b, ref)`
  - 426 `obsWays(o, a, b)`
  - 477 `obsTurnable(a, w, b, pre)`
  - 487 `obsDetour(a, b, depth = 3, ref)`
  - 506 `obsRoute(a, wps, auto)`
  - 510 `obsRoute0(a, wps)`
  - 543 `obsLoad(pts, ms)`
  - 546 `obsSail(pl, b)`

## `src/js/core/11c-leinett.js` (160 linjer)

---------- The fairway network (step 2 of the coast-wide Autonav, 08.10.2026) ----------

- **1** The fairway network (step 2 of the coast-wide Autonav, 08.10.2026)
  - 26 `lnetNear(p, km, max)`
  - 32 `lnetAhead(p, q, km, max, skip)`
  - 38 `lnetPath(srcs, dsts)`
  - 64 `lnetLoad(P)`
  - 79 `lnetAccess(p, i, sd, st, straight)`
  - 87 `lnetDists(srcs)`
  - 120 `lnetExit(A, end, sd, st)`
  - 159 `lnetRoute(from, to, sd, st)`

## `src/js/core/12-heat.js` (139 linjer)

---------- the echo-sounder heat map: how much fish there is around the boat ----------

- **1** the echo-sounder heat map: how much fish there is around the boat
  - 15 `heatTier()`
  - 22 `heatSpecies()`
  - 43 `heatSample(p, H)`
  - 53 `heatValue(v, sp)`
- **55** a usual haul, for the catch marks and the plan
  - 65 `heatSoakShare(kind, T)`
  - 70 `heatRigFactor()`
  - 75 `heatReset()`
  - 78 `heatTick()`
  - 116 `heatWork()`
  - 135 `heatAt(p)`
  - 138 `schoolDrift(sp, p, H)`

## `src/js/core/12r-radar.js` (267 linjer)

---------- the radar (steg 181, docs/planer/radar.md) ----------

- **1** the radar (steg 181, docs/planer/radar.md)
  - 38 `radarKind(eq, type)`
  - 47 `radarHorizonKm(h, ht)`
  - 50 `radarSeesKm(k, L)`
  - 55 `radarRangeKm(k)`
  - 60 `radarSpoke(p, a, rk, land)`
  - 75 `radarTargets(A, list, k, shadowAt, gs, wx)`
  - 93 `radarSeesTarget(k, p, n, gs, land)`
  - 99 `radarLos(p, q, rng, land)`
- **105** the pole buoys on the radar (steg 183, R3 of docs/planer/radar.md)
  - 108 `radarReflKm(k, hs)`
  - 113 `radarSeesBuoy(k, p, q, gs, hs, land)`
  - 120 `radarBuoys(k, p, sets, shadowAt, gs, hs, wx)`
  - 134 `fleetRadar()`
  - 137 `radarGearScan(land)`
  - 147 `radarLandCore(q)`
  - 154 `radarFlocks(k, p, flocks, shadowAt, gs, wx)`
  - 166 `radarDanger(t, win)`
  - 171 `sjvE19Hit(R, heard, radar)`
  - 177 `sjvSeenSafeM(seenKm, k)`
- **178** the precipitation on the radar (steg 184, R4 of docs/planer/radar.md)
  - 209 `radarRainKm(k, e)`
  - 213 `radarWxField(p, H, rk, gs, o)`
  - 244 `radarWxAt(F, q)`
  - 251 `radarWxPath(F, p, q, gs)`
  - 261 `radarWxHide(k, F, p, q, gs, sig, R0)`

## `src/js/core/12s-fugl.js` (114 linjer)

---------- the seabird feeding flocks (steg 182, docs/planer/radar.md R2) ----------

- **1** the seabird feeding flocks (steg 182, docs/planer/radar.md R2)
  - 29 `fuglFood(p, H, den)`
  - 40 `fuglMix(mo, lat, lon)`
  - 61 `fuglFlocks(p, H, r, den)`
  - 87 `fuglSpot(key, id, k, i, j, t0, den)`
  - 97 `fuglStr(key, c0, t0, den)`
  - 108 `fuglCount(f)`

## `src/js/core/13-work.js` (569 linjer)

work aboard: stations, and how the crew share them

- **1** work aboard: stations, and how the crew share them
  - 56 `catchGut(b)`
  - 61 `catchIce()`
- **62** the mate (Jonas 23.10.2026: «vi må kunne definere 1 fra mannskapet til å være styrmann ombord»): one of the crew, the same one
  - 65 `setMate(id)`
- **68** the skipper (Jonas 23.10.2026: «når jeg/brukeren ikke er ombord må det utnevnes en skipper og en styrmann ombord»): one of the crew,
  - 72 `actingSkipper()`
  - 73 `setSkipper(id)`
- **76** what a person is used to: minutes at each station (c.hab), fading by a fifth a month. The station with most of them, once it is
  - 79 `crewRole(c)`
  - 81 `habSeed(c)`
- **82** how good a person is at a station's work (1-5): you have the helm as the skipper, and at the rest the flat 3.2 from before
  - 86 `stSkill(c, k, ctx, sk)`
  - 104 `workScore(p, k, ctx, need, sk)`
  - 116 `restScore(p)`
- **130** the orders (Mannskapsstyring S2, docs/planer/mannskapsstyring.md; V1, V2, V3 and V5 A, Jonas 09.12.2026). Each in the crew is on
  - 144 `postOf(p)`
  - 145 `ordRest(c)`
  - 149 `postTiers(L, k)`
  - 153 `workWhy(p, k, ctx, sk)`
  - 164 `stPlaces(st, ctx)`
  - 175 `workCtx(as)`
- **191** the crew's own jobs as stations: where they may be worked (in port, or at sea while she goes or lies still: seaWork), how many can
  - 193 `jobsOpen(as)`
  - 194 `jobPlaces(j)`
  - 205 `jobCoop(j, n)`
  - 209 `jobW(j)`
  - 215 `jobRate(j, A)`
  - 222 `jobMinute(j, A)`
  - 235 `jobWait(j)`
  - 240 `workAssign(as)`
- **406** the boat's own hands at the quay (OB4, 11.11.2026, docs/planer/om-bord.md F10, F11, F23; Jonas 09.11.2026: «at arbeidet ombord
  - 414 `quayRoles(P, ctx)`
- **427** the deck washed down, the packed lunch and the cold, as roles on those on a break (OB14, 11.11.2026, docs/planer/om-bord.md F12,
  - 441 `washMin()`
  - 443 `deckWash()`
  - 445 `lunchNow()`
  - 446 `deckRoles(P, ctx)`
  - 463 `deckDoing(p)`
- **465** what a person does on a break (Jonas 23.10.2026: «La det også stå hva de gjør når de ikke har en aktiv arbeidsoppgave som feks: lener
  - 481 `crewVice(c)`
  - 483 `idleEnv()`
  - 491 `idleWeights(p, ctx, E, mates)`
  - 514 `idleAssign(P, ctx)`
  - 528 `idleText(p)`
  - 536 `workDoing(p)`
  - 546 `workTeam(st, g, as)`
  - 553 `workMinute()`

## `src/js/core/14-crewlife.js` (746 linjer)

life aboard: learning, meals, the rest rule and what the crew says

- **1** life aboard: learning, meals, the rest rule and what the crew says
- **3** learning: an hour on a station trains that skill. The young, the eager and the content learn fastest, and it gets
  - 6 `ageLearn(a)`
  - 13 `stationSkill(st)`
  - 32 `learnHour(c)`
- **42** meals (Ø8b M3, Jonas 06.11.2026: «Frokost 06:30, Lunsj 12:30, Middag 18:30, Nattmat 00:30», and «Mannskapet står ikke nødvendigvis
  - 53 `mealState()`
  - 54 `foodScore()`
  - 57 `nextMealAt(t)`
  - 63 `mealDue()`
  - 66 `crewAsleep(p, A)`
  - 70 `mealAwake(A)`
  - 75 `cookPick(P)`
  - 80 `mealMinute(A)`
  - 99 `serveMeal(q, cook, me, dish)`
- **111** what the crew says: lines driven by the situation and by each person's ways. [no, en, trait the line suits]
  - 228 `dialectAt(p)`
  - 229 `dialectOf(c)`
  - 233 `dialectText(key, text)`
  - 237 `crewDialect(c, text)`
  - 267 `crewSay(c, sit, vars)`
  - 289 `vitalsTalk(on)`
  - 299 `sayHour(H, on, hs)`
- **319** advice from those who know (Jonas 23.10.2026: «de kan gjerne ta initiativ og komme med kommentarer knyttet til driften om de vet
  - 323 `crewAdvice(H, on, W, fs)`
  - 337 `adviceGround(H)`
- **350** mistakes on deck (Jonas 23.10.2026: «Ja, det kan de godt gjøre. Det skaper realisme»): now and then a fish slips over the side, the
  - 354 `crewRand()`
  - 359 `crewSlip(team)`
  - 379 `railLost(kg)`
  - 387 `railWeek(id = S.cur)`
- **389** Del 2 of «mannskap med liv» (docs/mannskap-plan.md; Jonas 17.10.2026): each person's life beside the work
  - 395 `crewLife(c)`
  - 406 `lifeStory(c, no, en)`
  - 408 `lifeEarn(c, sum)`
  - 410 `lifeOff(c, days, no, en, sno, sen)`
  - 412 `lifeDay(c, H)`
  - 428 `lifeInjury(c, hs)`
  - 431 `lifeOffTick(c)`
  - 434 `lifeDepart(c)`
  - 453 `alumniGround(a)`
  - 458 `alumniStates(H)`
  - 465 `lifeHail(H)`
- **472** the small errands (Oppdrag 2, punkt 2; steg 45a, 12.11.2026; docs/planer/oppdrag-2.md, 5.6 in docs/systemer/folk-om-bord.md)
  - 489 `errandLine(c)`
  - 499 `errandMay(c)`
  - 505 `errandPick(c, r = crewRand)`
  - 520 `errandAskText(c, E)`
  - 529 `errLapse(c, E)`
  - 533 `errandHour(H)`
  - 555 `crewAskOpen()`
  - 556 `errandAnswer(id, yes)`
  - 566 `errandDone(c)`
  - 576 `alumniReturn(B)`
- **585** the apprentice (Oppdrag 2, punkt 8; steg 45b, 12.11.2026; docs/planer/oppdrag-2.md, 5.6 in docs/systemer/folk-om-bord.md)
  - 627 `laerTaken(B)`
  - 632 `laerMake()`
  - 642 `laerBors(B)`
  - 650 `laerSign(c)`
  - 656 `laerSkill(k)`
  - 658 `laerStream(p, H)`
  - 664 `laerGale(p, H)`
  - 666 `laerSaw(c, H, prev)`
  - 673 `laerAsk(c, k)`
  - 680 `laerAnswer(id, i)`
  - 690 `laerHour(H)`
  - 703 `laerDone(c, boat, hp)`
- **708** The breaking sea and the slamming (Ø9 F7; Jonas 13.11.2026: «Bare varsel og skrekk»): the most seasoned hand aboard calls it, at
  - 725 `crewBrott(kind, side)`

## `src/js/core/14b-sikkerhet.js` (622 linjer)

Ø11.6: man overboard (SK2 the risk, SK3 the event; docs/planer/lover-regler-sikkerhet.md kap. 6, docs/systemer/sjofart-og-lover.md kap. 6)

- **1** Ø11.6: man overboard (SK2 the risk, SK3 the event; docs/planer/lover-regler-sikkerhet.md kap. 6, docs/systemer/sjofart-og-lover.md kap. 6)
- **48** pure: the sea, the rate, the time in the water, the sight
  - 52 `mobSeaX(W, hs, r, full)`
  - 54 `mobSeaF(x)`
  - 57 `mobIcing(T, W, sst)`
  - 59 `mobRate(w, o)`
  - 60 `mobLimMin(T)`
  - 61 `mobAbleMin(T)`
  - 64 `mobSightKm(o)`
  - 72 `mobLee(H, p, k)`
  - 80 `mobRnd(k)`
- **82** who is on deck (core/13-work.js workAssign, every call; the minute's own call, as undefined, is kept)
  - 84 `mobDeck(P, as)`
  - 90 `mobWeight(p)`
  - 99 `mobOnDeck()`
  - 104 `mobState(H, W, hs)`
- **111** when the game is open, on the boat she follows, and she can do something
  - 112 `mobLive()`
  - 114 `mobCan()`
- **121** the minute (core/05-vessels.js risk): the event going on, or the dice
  - 122 `mobRisk(W, hs)`
  - 139 `mobNear(q, on, o)`
  - 145 `mobRec(r)`
- **147** the rescue: the rescue boat from the nearest station, or the helicopter when it is there sooner
  - 148 `mobRescue(p)`
- **162** the fall
  - 163 `mobStart(q, on, o)`
  - 189 `mobHalt()`
  - 201 `mobVhf(M)`
- **211** where she is, and what is seen (live: at fraction f of the minute)
  - 212 `mobAt(f)`
  - 215 `mobAlong()`
  - 218 `mobSightOf(p, buoyOnly)`
  - 226 `mobSeen(pos)`
- **229** the player's actions (ui/10s-mob.js): the MOB mark, the lifebuoy, Autonav: MOB, the lift
  - 230 `mobMark(pos)`
  - 238 `mobThrow(pos)`
  - 246 `mobTarget()`
  - 258 `mobRoute()`
  - 279 `mobLiftOpts(pos, kn)`
  - 291 `mobLift(how, pos, kn)`
  - 306 `mobLiftHolds()`
- **312** the minute of the event
  - 313 `mobStep()`
  - 335 `mobAway()`
- **343** the end: who got her up, the sick leave (V8 A), the report after § 475 and § 47, the badge
  - 344 `mobEnd(out, how)`
  - 374 `withVesselId(vid, fn)`
  - 380 `mobReport(M, tIn, out, how, days)`
  - 387 `mobCrewHour()`
- **394** Ø11.7: the emergency stop, the near misses on the Sikkerhet card, distress near by (SK4, SK6, L8; docs/systemer/sjofart-og-lover.md kap. 7)
  - 405 `mobStop(g, W, hs)`
- **421** SK6 the near misses the log tells of: shallow water ahead that Autonav stopped for (core/05-vessels.js sailReplan, the net under
  - 425 `mobScan()`
  - 439 `mobSafeTrip(t0)`
  - 465 `mobLearn(k)`
  - 468 `mobSafeRows(max)`
- **493** L8 distress near by (sjøloven § 135 «Havsnød», kapittel 6 «Skipsføreren»; the text is read only in summary on Lovdata, kap. 2.2)
  - 508 `sosCan()`
  - 513 `sosMinute(W, hs)`
  - 522 `sosPlace(k)`
  - 531 `sosRadio(no, en)`
  - 533 `sosCall(k, p)`
  - 552 `sosStep(Q)`
  - 557 `sosSweep()`
  - 559 `sosOther(Q)`
  - 565 `sosDecline()`
  - 567 `sosAnswer()`
  - 581 `sosMobStart(Q, eta)`
  - 594 `sosMobEnd(M, out, how)`
  - 618 `sosNpc()`

## `src/js/core/15-energy.js` (244 linjer)

your own energy: a day at sea empties it, a night ashore fills it

- **1** your own energy: a day at sea empties it, a night ashore fills it
  - 14 `alarmAck()`
  - 49 `jobsMineUntil()`
  - 56 `jobsCallMe()`
  - 66 `jobsRestBack()`
  - 80 `restRate(b)`
  - 91 `restStart(must)`
  - 110 `restEnd(quiet)`
  - 116 `restMinute()`
  - 131 `rorbuTip(p)`
  - 135 `restTip(b)`
- **145** Skippertak (Jonas 12.10.2026): an energy drink, for real money only (never for the game's kroner), in three sizes
  - 159 `fleetCrews()`
  - 162 `giveSkip(k, end, t0)`
  - 177 `energyMinute()`
  - 203 `fallAsleep(v, doze)`
  - 219 `wakeUp()`
  - 225 `wakeEarly(back)`
  - 237 `sleepDrift(H)`

## `src/js/core/16-helm.js` (296 linjer)

MANUAL HELM (the user's wish 03.10.2026)

- **1** MANUAL HELM (the user's wish 03.10.2026)
  - 15 `helmIdle()`
- **16** the engine between the lever and the screw (S1 of docs/planer/styr-selv.md, 22.12.2026)
  - 24 `shaftStep(q, ord, h, C)`
  - 36 `screwAt(P, n, u, out = {thr:0, cap:0})`
  - 44 `helmLever(P, u)`
- **49** her hull under the hand: the calibration's numbers (dynCal, Autonav's), with what Autonav's line does not need
  - 69 `helmHull(cal, kg = 0)`
  - 79 `helmRudder(cal, P)`
  - 85 `helmPar(b, cal)`
  - 91 `helmShaft(h)`
  - 92 `helmOn()`
  - 94 `simRate()`
- **95** her own pace under the hand (S2 of docs/planer/styr-selv.md, 22.12.2026; Jonas: «Jeg mener fortsatt at båtene må kunne gå "like
  - 109 `boatRate()`
  - 112 `paceAt(u, top, cap, R)`
  - 118 `paceStep(q, dt, T, yr, rud, R)`
  - 126 `helmRun(d, dt)`
  - 138 `paceFree(dt)`
  - 140 `seenKn(b = S.boat)`
  - 141 `helmCan()`
  - 143 `helmTake()`
  - 156 `helmOff()`
- **157** the orders (S3 of docs/planer/styr-selv.md, 23.12.2026; Jonas: «gass til høyre og ror til venstre på mobil», a keyboard and the
  - 168 `telAt(thr)`
  - 169 `helmOrder(i)`
  - 170 `helmStepBy(k)`
  - 172 `helmWheel(n)`
  - 173 `helmWheelBy(k)`
  - 175 `helmSide(bow, stern)`
- **176** the course lock (S3)
  - 189 `helmUnlock(why)`
  - 194 `helmLock(on)`
  - 203 `helmLockBy(k)`
  - 206 `lockAhead(q, u)`
  - 220 `lockWheel(q, d, P, cal, h)`
  - 228 `lockRun(d, s)`
  - 239 `helmLeave()`
  - 246 `helmHidden(hid)`
  - 249 `helmSlip()`
  - 251 `helmStep(dt)`
  - 258 `helmPose(frac)`
  - 267 `moorAll(p, r)`
  - 279 `helmMoorable()`
  - 283 `helmMoor()`
  - 285 `helmCast()`
  - 291 `helmCastDone(pid, kind)`

## `src/js/core/16b-dyn.js` (1230 linjer)

HOW THE BOAT MOVES: a manoeuvring model (Fysikk 1; Jonas 18.10.2026)

- **1** HOW THE BOAT MOVES: a manoeuvring model (Fysikk 1; Jonas 18.10.2026)
  - 33 `dynHumpG(Fr)`
  - 35 `dynRes(P, u, capF = 1)`
  - 38 `dynPar(V)`
  - 73 `dynInt(P, s, thr, rud, h, capF, E, tb, ts)`
  - 121 `dynMove(s, h, E)`
- **127** the stream (Ø9 F8b, docs/planer/fysikk-4-sjo-og-skrog.md F8)
  - 137 `curSogF(C, hd, v)`
  - 146 `curLegH(a, w, vKn, H)`
  - 158 `dynSog(b = S.boat)`
  - 165 `sailSogF(b = S.boat)`
  - 169 `driftVec(b = S.boat)`
  - 194 `dynThrEq(P, u, capF)`
  - 196 `dynUeq(P)`
- **197** the calibration: measured on the model itself, once a vessel
  - 198 `dynTurn(P, V, u0 = V.vcruise * KN_MS)`
  - 209 `dynAccel(P)`
  - 215 `dynStops(P)`
  - 220 `dynCal(key, sx = 1)`
  - 244 `dynCalEng(base, sx, ck)`
  - 251 `dynCalOf(b = S.boat)`
  - 253 `dynCalRun(key, V, P, sx)`
  - 275 `dynStopDist(cal, v)`
  - 279 `dynVStop(cal, d)`
- **280** the wind and the sea on her this tick (Fysikk 2)
  - 293 `dynEnv(b, d, cal, H, dtG = 0)`
- **332** squat, the bank and the shallow water (Ø9 F5, docs/planer/fysikk-4-sjo-og-skrog.md; Barrass, Norrbin, Schlichting)
  - 338 `dynSquat(P, u, narrow)`
  - 345 `dynShallowF(P, h, v)`
  - 352 `dynWall(O, x, z, cap)`
  - 365 `dynBankF(P, d0, gl, h)`
  - 371 `dynBank(E, d, P, force)`
  - 377 `dynBankAt(E, d, P, k, force)`
  - 390 `keelClear(b = S.boat, H = S.t / 60)`
- **394** contact: the hull against the piers, the breakwaters and the harbour units' quays (Fysikk 2)
  - 409 `dynObsNear(X, Y, R, free)`
  - 416 `dynInside(O, x, z)`
  - 425 `dynContact(b, d, P, O)`
- **452** with no way on: she drifts (Fysikk 2)
  - 458 `dynDrift(type, p, H)`
  - 497 `lieHelmCan(why)`
  - 503 `lieTurn(type, hd, D, U, drogue)`
  - 514 `gearBuoyNear(p)`
  - 516 `gearLieCrew()`
  - 519 `gearWatch(b)`
  - 528 `lieDrift(H)`
- **585** the state, in step with the boat the rest of the game reads
  - 586 `dynState(b)`
  - 597 `dynWrite(b, d)`
  - 602 `dynCan()`
  - 608 `dynLive()`
  - 613 `dynPose()`
  - 622 `dynRest()`
  - 623 `dynLivePose(frac)`
  - 625 `dynHaltNeed()`
- **626** the tick
  - 627 `dynTick(dt)`
  - 643 `dynMinute(H, W)`
- **650** by hand (16-helm.js): the throttle and the rudder into the model
  - 651 `dynHelm(d, dtG)`
- **673** the line she follows: out from the quay, the route's waypoints as the chart plotter draws them, to the harbour she ends in
  - 675 `dynLineBuild(pl, dep)`
  - 748 `dynLineNudge(P, wpAt, pl, iEnd, iOut, bz)`
  - 767 `landPush(a, b, ok)`
  - 785 `landSail(pl, b)`
  - 803 `dynLineHarb(P, wpAt, pl, iEnd, iOut, iFrom, bz)`
  - 886 `dynHandsPast(T, pl, L)`
  - 897 `dynHandsOn(pl)`
  - 899 `dynHands(T, k)`
  - 905 `dynTight(T, c)`
  - 919 `dynLineAt(T, s)`
  - 925 `dynSeg(T, s)`
  - 926 `dynSegHd(T, i)`
  - 927 `dynLineProj(T, x, z, s0, back = 30)`
  - 937 `dynLineHd(T, s, r0)`
  - 944 `dynGroundAhead(T, s, look)`
  - 960 `dynAvoid(d, P)`
- **986** the autopilot
  - 987 `dynAuto(d, dtG)`
  - 1229 `dynTrackView()`

## `src/js/core/16e-anvtreff.js` (60 linjer)

THE CATCH: WHERE THE PLAYERS' BOATS TOUCH WHAT IS NOT CLEAN WATER (the autonav routine's «fangsten», Jonas 18.11.2026:

- **1** THE CATCH: WHERE THE PLAYERS' BOATS TOUCH WHAT IS NOT CLEAN WATER (the autonav routine's «fangsten», Jonas 18.11.2026:
  - 18 `anvHow(pl)`
  - 22 `anvTick()`
  - 34 `anvLook(c)`

## `src/js/core/16c-hull.js` (207 linjer)

---- Fysikk 3: what the blows and the groundings do to the hull (Jonas 18.10.2026: «kollisjoner og grunnstøting skal få

- **1** Fysikk 3: what the blows and the groundings do to the hull (Jonas 18.10.2026: «kollisjoner og grunnstøting skal få
  - 21 `hullD(b = S.boat)`
  - 23 `hullOld(b = S.boat)`
  - 26 `hullSync(b = S.boat)`
  - 28 `hullLeak(b = S.boat)`
  - 35 `hullHit(kn, E, what, b = S.boat)`
  - 45 `hullSay(r)`
  - 52 `bedRock(p)`
  - 60 `hullGround(p, kn, b = S.boat)`
  - 69 `hullMinute()`
  - 92 `hullCost(b = S.boat, d = b.dmg || {})`
- **99** the hull insurance (kasko)
  - 104 `kaskoSign(b = S.boat)`
  - 110 `kaskoEnd(b = S.boat)`
  - 112 `kaskoHour()`
  - 118 `hullLeft(b = S.boat)`
  - 125 `hullBill(b = S.boat)`
  - 131 `hullOrder(auto, b = S.boat)`
  - 146 `hullMended(j, b = S.boat)`
- **153** The slamming in the minute step (Ø9 F7; Jonas 13.11.2026: «Bare varsel og skrekk»): repeated hard slams at speed make the crew
  - 167 `slamRate(b = S.boat, H = S.t / 60, hard = 1)`
  - 199 `slamMinute()`

## `src/js/core/17-farbar.js` (1006 linjer)

FARBARHETSKARTET: ONE TRUTH ABOUT WHAT A BOAT CAN SAIL OVER AND UNDER (Autonav 2.0 F1, steg 141, 23.11.2026)

- **1** FARBARHETSKARTET: ONE TRUTH ABOUT WHAT A BOAT CAN SAIL OVER AND UNDER (Autonav 2.0 F1, steg 141, 23.11.2026)
- **35** the boat as the map asks about her
  - 37 `farbBoat(type)`
  - 39 `farbHull(X, Z, psi, boat)`
  - 44 `farbHalfW(f, boat)`
  - 51 `farbKeelPts(boat, rim)`
- **60** a thing, and how far a point is from it
  - 64 `farbSegD(x, z, ax, az, bx, bz)`
  - 65 `farbInPoly(P, x, z)`
  - 67 `farbD(o, x, z)`
- **80** her outline (a convex polygon P) against a point, a line and a thing
  - 82 `farbPtPoly(P, x, z)`
  - 87 `farbSegPoly(P, ax, az, bx, bz)`
  - 94 `farbRingD(P, Q)`
  - 97 `farbUnitRings(U)`
  - 99 `farbPolyD(P, o)`
  - 113 `farbMoloR(o, y)`
  - 115 `farbCoreDp(o, x, z)`
  - 116 `farbCoreD(P, o)`
  - 120 `farbApart(Q, r, X, Z, s, c, hl, hb)`
  - 121 `farbApartL(ax, az, bx, bz, X, Z, s, c, hl, hb)`
  - 123 `farbApartO(o, X, Z, s, c, hl, hb)`
  - 132 `farbBB(o)`
  - 138 `farbPut(M, o)`
  - 141 `farbBridge(M, br)`
- **145** the layers
  - 150 `farbOver(M, tx, ty, id, get)`
  - 158 `farbRun(g)`
  - 162 `farbTurn0()`
  - 163 `farbRunA(g)`
  - 180 `farbSiteM()`
  - 192 `farbGlob()`
  - 209 `farbInZone(Z, x, z)`
  - 248 `farbMarina(cx, cz, rel, docks, water)`
  - 272 `farbTile(t)`
  - 282 `farbMarks(k)`
  - 286 `farbShoreG(x, z)`
  - 312 `farbRocks(i, j)`
- **314** the harbours' pockets
  - 321 `farbPockets(x, z)`
  - 330 `farbSegOutD2(PK, x, z, ax, az, bx, bz)`
  - 346 `farbWalls(b)`
- **348** the world under the things: land, the coast's distance, the depth, the tide
  - 350 `farbLand(x, z)`
  - 357 `farbCoast(x, z, cap, raw)`
  - 373 `farbDepthRaw(x, z)`
  - 376 `farbTideP(x, z)`
  - 384 `farbTide(H, x, z)`
  - 391 `farbSitePit(x, z, all)`
  - 395 `farbSameBox(x, z, u, v, e = 0)`
  - 402 `farbDepth(x, z, off)`
  - 410 `farbKeel(x, z, boat, H, squat, off)`
- **412** what is known
  - 415 `farbTilesIn(x0, z0, x1, z1, R, T)`
  - 416 `farbKnown(x, z, R)`
  - 427 `farbBlocks(x0, z0, x1, z1)`
  - 433 `farbNeed(pts, padKm = 1.5, ms = 60000)`
- **458** the questions
  - 460 `farbGather(x, z, R)`
  - 481 `farbGone(o, n, buf = FARB.buf)`
  - 492 `farbBoats(x, z)`
  - 497 `farbNearest(x, z, cap, boat, opt)`
  - 508 `farbClear(x, z, boat, cap, opt)`
  - 511 `farbCoastSegs(x0, z0, x1, z1)`
  - 527 `farbWallTouch(P, X, Z, W, m, bb)`
  - 532 `farbBoatTouch(X, Z, psi, boat, m, out, P)`
  - 551 `farbWet(M, x, z, off, need)`
  - 552 `farbPose(X, Z, psi, boat, H, opt)`
- **596** the strip her hull goes over, looked at once
  - 602 `farbStrip(a, b, boat, H, opt)`
  - 621 `farbStripWater(a, b, boat, lvl, lim, off, seek)`
  - 644 `farbShoreOk(x, z, s, p, q, t, h, base, e)`
  - 651 `farbSteep(x, z, u, v, e = 0)`
  - 656 `farbNode(x, z)`
  - 660 `farbSteepOn(node, x, z, u, v, g, e = 0)`
  - 665 `farbClip(x, z, u, v, x0, z0, x1, z1)`
  - 667 `farbCellSteep(node, i, j)`
  - 674 `farbCoarse(node, i, j)`
  - 684 `farbCellCut(node, i, j)`
  - 692 `farbKeelSide(boat)`
  - 696 `farbAround(Q)`
  - 705 `farbSweep(p0, p1, boat, H, opt)`
- **756** THE FIELD: THE DISTANCE AND THE DEPTH ON A GRID, WORKED OUT IN A WORKER
  - 774 `farbFieldBuild(J)`
  - 889 `farbSegOutParts(PK, ax, az, bx, bz)`
  - 974 `farbFieldWorker()`
  - 982 `farbFieldAsk(J)`
  - 984 `farbFieldTile(cell, fx, fz)`
  - 987 `farbFieldNeed(x0, z0, x1, z1, cell = 2, opt)`
  - 994 `farbFieldOne(cell, fx, fz, key, ver, here)`
  - 1004 `farbFieldAt(x, z, cell = 2)`

## `src/js/core/17b-bane.js` (183 linjer)

BANEN: THE WAY AS A TRAJECTORY SHE CAN SAIL (Autonav 2.0 F2, steg 142, 24.11.2026)

- **1** BANEN: THE WAY AS A TRAJECTORY SHE CAN SAIL (Autonav 2.0 F2, steg 142, 24.11.2026)
  - 13 `baneBoat(type, kn)`
  - 27 `baneBuild(pts, o)`
  - 41 `baneAt(B, s)`
  - 51 `baneEnd(B, s)`
  - 52 `baneBeside(W, s, q)`
  - 56 `baneBefore(o, v1, d)`
  - 59 `baneSpeed(B)`
  - 71 `baneV(B, s)`
  - 72 `baneS(B, t)`
  - 76 `banePts(B)`
  - 98 `baneFri(B, boat, H, opt)`
  - 106 `baneLeg(pl)`
  - 110 `baneDrop(pl, g)`
  - 112 `baneAdrift(pl, g, x, z)`
  - 113 `baneOf(g)`
  - 125 `baneCap(pl, B, s, t = S.t)`
  - 138 `baneSail(pl, b, left0, W, T = 60)`
  - 164 `banePass(pl, b, g, Y, s)`
  - 175 `baneTick(pl, b, d, dt, o)`

## `src/js/core/17c-plan.js` (848 linjer)

PLANLEGGEREN: THE WAY FOUND ON THE FIELD, AND CHECKED ON THE MAP (Autonav 2.0 F2, steg 142, 24.11.2026)

- **1** PLANLEGGEREN: THE WAY FOUND ON THE FIELD, AND CHECKED ON THE MAP (Autonav 2.0 F2, steg 142, 24.11.2026)
  - 31 `planMake()`
- **174** the squares and the tube
  - 363 `planWorker()`
  - 371 `planWhy(r)`
  - 377 `planCoarseM(ax, az, bx, bz, grow)`
  - 390 `planNeeds(boat, sq, lv, side, F, c2)`
  - 399 `planSquat(sqV, v)`
  - 411 `planShallowEnd(B, x, z, boat, H, hit, opt)`
  - 421 `planGiveUp(hit, n, max)`
  - 424 `planBlockOf(hit, boat, side, c2, tries, seen)`
  - 446 `planSkip(h, X, Z, a, b, own, L, zn, ends)`
  - 468 `planAgainCap(exp, len, o)`
  - 469 `planOmvei(len, h0)`
  - 476 `planBoat(type, x, z)`
  - 478 `planHavnNear(kept, H, L)`
  - 483 `planFresh(part)`
  - 485 `planLowWater(H0, hrs, ax, az)`
  - 489 `planZones(boat, Hmin, side, own, ax, az, bx, bz, opt, dep, arr)`
  - 497 `planSweepOpt(boat, side, sq, P, skip)`
  - 500 `planJoined(sqV, o)`
  - 503 `planShore(B, K, ax, az)`
  - 507 `planHavnReach(total, ends, join)`
  - 521 `planBane(a, b, type, opt)`
  - 740 `planDry(a, b, ty, opt)`
  - 748 `planMoor()`
  - 753 `planAside(Q, B, hit, st, boat, m)`
  - 770 `planEnd(pid, type, kind)`
- **771** the harbour search with her heading (G2, steg 142, 27.11.2026)
  - 817 `planHavnMoves(L, B)`
  - 821 `planHavnPts(bp, L, B, mv)`
  - 827 `planHavn(bp, goal, L, B, free, o)`
  - 830 `planHavnRev(P)`
  - 834 `planInto(pl, R, i0, i1)`
  - 844 `planEdition(host, ch)`
  - 845 `planChannel()`
  - 847 `planOn()`

## `src/js/core/17d-styr.js` (597 linjer)

STYRINGEN: SHE IS CARRIED ALONG THE BANE WHILE THE GAME IS LOOKED AT (Autonav 2.0 F3, steg 143, 27.11.2026)

- **1** STYRINGEN: SHE IS CARRIED ALONG THE BANE WHILE THE GAME IS LOOKED AT (Autonav 2.0 F3, steg 143, 27.11.2026)
  - 11 `styrTick(b, d, dtG)`
  - 23 `styrOn(pl)`
  - 26 `styrWait(pl)`
  - 32 `styrWaiting()`
  - 43 `styrDrift(pl, g, b)`
  - 56 `styrBound(vid, fn)`
  - 60 `styrGoals(pl)`
  - 64 `styrBare(pl)`
  - 66 `styrMap(pid)`
  - 76 `styrFind(find, a, z, ty, o)`
  - 84 `styrOrigin(b)`
  - 88 `styrAtOrigin(pl, b)`
  - 93 `styrHours(B, speed)`
  - 100 `styrPlot(goals, speed, hour, find, how = {})`
- **134** the trips that begin by themselves (F5, steg 145): the standing plan's, a mission's, a way home
  - 139 `styrSure(goals, speed, o)`
  - 148 `styrWay(pl, find)`
  - 165 `styrFirst(pl, b)`
  - 172 `styrNone(pl, b, why)`
  - 178 `styrTur(pl, find)`
  - 184 `styrAsk(pl, b)`
- **189** the one place the rest of the game asks for a way
  - 195 `autoVei(a, b, aPort, bPort, opt)`
  - 205 `styrThin(Q)`
  - 248 `styrIn(B, v)`
  - 251 `styrNeed(pl)`
  - 263 `styrDue(pl, b)`
  - 277 `styrShallowStop(pl, b, w)`
  - 288 `styrPlan(pl, find)`
  - 304 `styrLeg(pl, g, find)`
  - 336 `styrRoom(boat)`
  - 337 `styrTraffic(pl, g, B, boat, start, end)`
  - 359 `styrMinute(pl, g, B, b, start, end)`
- **380** giving way on the bane (22.12.2026)
  - 396 `styrLeaves(K, n, t)`
  - 405 `styrPass(B, s, f, vc, n, gs)`
  - 423 `styrTrack(n, t)`
  - 427 `styrGap(a, b)`
  - 446 `styrVikMap(B, u, v)`
  - 452 `styrNow()`
  - 453 `styrPast(B, s, H)`
  - 462 `styrVikAll(it)`
  - 463 `styrVikStep()`
  - 469 `styrMost(B, s, f0, vc, list, gs)`
  - 470 `styrVik(pl, g, B, b, s, t, n, list, vc, gs, soon = true)`
  - 515 `styrMem(pl)`
  - 517 `styrGive(pl, g, B, b, s, t = S.t)`
  - 565 `styrFogV(pl, p, t)`
  - 577 `styrWatch(pl, b, d)`

## `src/js/core/17e-hovedled.js` (452 linjer)

HOVEDLEDEN: THE LONG WAYS OVER A BAKED NET OF FAIRWAYS (Autonav 2.0 F4, steg 144, 27.12.2026)

- **1** HOVEDLEDEN: THE LONG WAYS OVER A BAKED NET OF FAIRWAYS (Autonav 2.0 F4, steg 144, 27.12.2026)
- **23** the file
  - 38 `hledRead(b)`
  - 48 `hledSeaRead(h, B)`
  - 50 `hledSeaAt(O, x, z)`
  - 52 `hledDeep(I, J)`
  - 57 `hledClear(N, x, z, need, known)`
  - 60 `hledSeaLine(O, x0, z0, x1, z1, most)`
  - 63 `hledLeads(h, V)`
  - 70 `hledLeadPts(N, e, R, T, vAt)`
  - 73 `hledNet(N)`
  - 79 `hledVer()`
  - 80 `hledGet()`
- **86** what a boat can use
  - 92 `hledNeeds(D, boat, sq, side, R, slow, vAt)`
  - 96 `hledV(P, vmax, room)`
  - 112 `hledTurn(q, f, w, l)`
  - 120 `hledTurns(N, q, boat, sq, vAt)`
  - 126 `hledTurnAt(N, q, open, i, j, f, l)`
- **131** the way through the net
  - 133 `hledHeap()`
  - 174 `hledPts(N, q, open, P)`
  - 187 `hledFar(e, len, d, p, s)`
  - 193 `hledClose(e, m)`
- **195** on to the net and off it
  - 213 `hledNear(N, open, co, F, X, Z, end, ban)`
  - 224 `hledOut(pts, F, c0)`
  - 232 `hledMay(a, b, opt)`
  - 233 `hledWant(a, b, opt)`
  - 235 `hledQuick(a, b, opt)`
- **236** from berth to berth by the ready ways (steg 142, the waiting time)
  - 243 `hledLeadsOf(N, id, ty, inn, boat, sq, vAt, open)`
  - 245 `hledFor(N, ty, boat, bb, side, sq, vAt)`
  - 251 `hledSeaEnds(N, open, x, z)`
  - 260 `hledOuter(N, c)`
  - 262 `hledGrid(N, c)`
  - 264 `hledPull(N, P)`
  - 267 `hledReady(a, b, ty, opt, N, boat, bb, side, sq, P, vAt)`
  - 328 `hledShe(ty, a, opt)`
  - 332 `planWarm()`
  - 337 `hledFast(a, b, type, opt)`
  - 345 `hledShorter(R, a, b, ty, opt)`
  - 354 `hledFind(R, a, b, ty, opt)`
  - 364 `hledBane(a, b, type, opt, late)`
  - 434 `hledAlong(B, p, after)`
  - 438 `hledJoin(Ra, pts, Rb, o, h, v)`

## `src/js/core/17f-kortvei.js` (122 linjer)

---------- The short trip (Autonav 2.0, steg 142, the waiting time) ----------

- **1** The short trip (Autonav 2.0, steg 142, the waiting time)
  - 19 `kortCells(x0, z0, x1, z1, c, full, slow, hid, thin)`
  - 34 `kortNet(C, N, open)`
  - 60 `kortPull(C, P, K)`
  - 66 `kortLines(SA, SB, most)`
  - 72 `kortBox(a, b, grow)`
  - 75 `kortSea(a, b)`
  - 78 `kortMay(a, b, need)`
  - 89 `kortPlaces(N, e, p, inn, ty, boat, bb, sq, vAt, open)`
  - 94 `kortWay(a, b, ty, opt, N, boat, bb, side, sq, vAt, open, under, say,…)`

## `src/js/core/18-fakta.js` (252 linjer)

The handbook's facts (OV1, 14.12.2026, docs/planer/handbok-oppslagsverk.md)

- **1** The handbook's facts (OV1, 14.12.2026, docs/planer/handbok-oppslagsverk.md)
  - 97 `hbKvote(p)`
  - 113 `hbHjemmel(p)`
  - 121 `hbHandel(p)`
  - 139 `hbHavn(p)`
  - 157 `hbOV6(p)`
  - 180 `hbFakta(key)`
  - 211 `hbVis(v, lang)`
  - 221 `hbMerker(s)`
  - 223 `hbTekst(s, lang)`
  - 246 `hbTabell(key, lang)`
- **250** the coast goes in (01-world.js, at the top): last in the core, so every block in onCoast above is there, and before anything in src/js/ui/

## `src/js/ui/01-i18n.js` (137 linjer)

the logo (src/brand/logo.svg, the user's anchor of 03.11.2026), filled with currentColor: the sign-in's gate (ui/10f-cloud.js) and the

- **10** i18n
  - 123 `t(k, ...a)`

## `src/js/ui/02-format-state.js` (365 linjer)

---------- formatting ----------

- **1** formatting
  - 3 `dayKey(d)`
  - 4 `dayNum(k)`
  - 8 `holdFmt()`
  - 14 `holdBar(HF, cls)`
  - 18 `fmt(n, d = 0)`
  - 19 `kr(n)`
  - 26 `cashFx(delta)`
  - 49 `realMin(gameMin)`
  - 50 `realDur(gameMin)`
  - 58 `inReal(gameMin)`
  - 60 `gameDur(gameMin)`
  - 63 `durBoth(gameMin)`
  - 65 `whenTxt(T)`
  - 66 `dur(h)`
  - 70 `hm(H)`
  - 71 `dayStr(H)`
  - 72 `clockStr(H)`
  - 73 `coordStr(p)`
  - 79 `dirName(deg)`
- **82** persistence
  - 94 `tabMark()`
  - 95 `tabMine()`
  - 101 `tabLose()`
  - 117 `saveJson(o)`
  - 149 `saveStore(j)`
  - 164 `saveFreedTell(j, still)`
  - 175 `saveRaw()`
  - 177 `saveFullTell(on, e)`
  - 188 `save()`
  - 194 `saveStoreKb()`
  - 195 `saveStoreKeys()`
  - 199 `migrateV2(o)`
  - 211 `load()`
- **237** UI state
  - 248 `booting()`
  - 249 `loaderGone()`
  - 258 `toastPlace(el)`
  - 264 `toastClear()`
  - 268 `awayQuiet()`
  - 269 `toast(msg, ms)`
  - 288 `rawCode(raw)`
  - 292 `saveCode(attempt)`
  - 313 `codeRead(code, manual = false)`
  - 341 `loadCode(code, fromCloud = false)`
  - 344 `loadDecoded({raw, o}, fromCloud)`
  - 354 `loadFull(raw, e)`

## `src/js/ui/03a-chart.js` (226 linjer)

THE CHART'S VECTORS (phase K7 of the coast plan): the coast by level of detail, the graticule and the place names

- **1** THE CHART'S VECTORS (phase K7 of the coast plan): the coast by level of detail, the graticule and the place names
  - 12 `vReader(b)`
  - 21 `vecPath(v, sc, tol, keep)`
  - 41 `chartPath0(px, out)`
  - 55 `chartRings0(v)`
  - 66 `chartPath0In(out, box)`
  - 111 `vecPathsIn(v, sc, r)`
  - 123 `chartPathsIn(pk, r)`
  - 124 `chartPath(pk, lv, px)`
  - 127 `chartCoast(ctx, x0, y0, kx, ky, W, H, dpr, fish)`
  - 162 `fmtDM(v, pos, neg)`
  - 166 `chartGrid(ctx, x0, y0, kx, ky, W, H, dpr, fish)`
- **187** the place names
  - 190 `chartNamesOf(pk, entry, sc, ox, oy)`
  - 203 `chartNamesSvg(vx0, vy0, vx1, vy1, u, taken, part)`

## `src/js/ui/03-map.js` (993 linjer)

---------- map ----------

- **1** map
  - 2 `followChart()`
  - 11 `applyView()`
  - 24 `toMap(cx, cy)`
  - 26 `txt(p, s, cls, size, extra = '')`
  - 38 `placeOwnIds()`
  - 42 `placeOwn(p, ids)`
  - 44 `plotCol(d)`
  - 45 `cssRGB(name)`
- **46** chart painted at screen resolution for the current view (crisp at any zoom, like a real chart plotter)
  - 59 `chartView(scale)`
  - 65 `paintChart(scale)`
  - 80 `chartPan()`
  - 86 `chartWhole(V)`
  - 92 `chartCompose(V, tiles, budget)`
  - 126 `chartWork()`
  - 137 `chartFlush()`
  - 143 `chartTile(V, i, j, q)`
  - 159 `chartWant(V)`
  - 167 `chartPump()`
  - 177 `chartLoadLine()`
  - 183 `chartWarm(wps)`
  - 190 `chartWarmNext()`
  - 194 `chartCame(pk)`
  - 209 `ruLayerCanvas(A)`
  - 218 `chartVectors(V, again)`
  - 277 `chartRaster(d, PW, PH, x0, y0, pkx, pky, V, st)`
  - 284 `chartRasterJob(d, PW, PH, x0, y0, pkx, pky, V, st, scr)`
  - 407 `scheduleChart()`
  - 410 `renderBase()`
  - 424 `updateMapButtons()`
  - 440 `tapName(mp, rr)`
  - 459 `renderStatic()`
  - 585 `placeNoGo(p)`
  - 587 `portIcon(p, s, u)`
  - 612 `anchorPath(x, y, s, u)`
  - 620 `soundingsSvg(vx0, vy0, vx1, vy1, u, taken)`
  - 639 `scheduleStatic()`
  - 644 `aisTrack(id, H)`
  - 649 `aisInfo(n)`
  - 668 `sjvChartSvg(u, bp)`
  - 680 `driftSvg(u, bp)`
  - 692 `renderAisCard()`
  - 700 `curArrowsOf(q, u, H, lab, halo)`
  - 713 `curArrowsSvg(u)`
  - 731 `renderDyn()`
  - 839 `pinAdd(mp)`
  - 844 `pinOpen(id, fresh)`
  - 864 `pinKb()`
  - 899 `ptrUp(e)`
  - 929 `unzoom()`
  - 936 `portByLabel(pt)`
  - 942 `addWaypoint(pt, exact)`

## `src/js/ui/03b-route.js` (551 linjer)

---------- the route editor: waypoint names, a timeline for the list, undo and redo, moving and inserting points ----------

- **1** the route editor: waypoint names, a timeline for the list, undo and redo, moving and inserting points
  - 9 `wpNos(list)`
  - 12 `draftRemove(i)`
  - 14 `legJoin(rows, join)`
  - 16 `wpTag(w)`
  - 22 `draftOrigin()`
  - 27 `draftTimeline()`
- **45** history: every change to the draft can be undone and redone, 100 steps per vessel; it is not saved
  - 48 `draftEdit(fn)`
  - 53 `draftUndo()`
  - 54 `draftRedo()`
  - 55 `draftForget(all)`
  - 59 `routeChanged()`
- **61** the floating undo and redo buttons over the zoom buttons on the chart
  - 63 `renderRouteTools()`
  - 87 `routePlayMode()`
  - 95 `routePause()`
  - 102 `routePlay()`
  - 109 `routeUndoRedo(redo)`
- **111** moving a point with a finger, and inserting one on a leg with its «+» handle
  - 116 `legEnds(i)`
  - 118 `insHandles()`
  - 123 `routeGrab(mp)`
  - 134 `routeDragMove(g, mp)`
  - 139 `routeDragCancel(g)`
  - 140 `routeDragEnd(g)`
  - 152 `routeFocus(i)`
  - 162 `wpChip(i)`
  - 185 `mapToClient(p)`
- **187** «Autonav» (the button in the chart plotter, and the dock's Auto-nav): the next tap on the chart is where to go, and the route
  - 190 `leiaArm(on)`
  - 200 `draftWay(start, goal, aPort, gPort, atN, port, nt)`
  - 248 `draftPlotKey()`
  - 249 `draftPlotCurrent()`
  - 253 `draftPlotGoals()`
  - 254 `draftPlotHour()`
  - 255 `draftPlotError(shallow)`
  - 291 `draftPlotPut(job, pl, whole)`
  - 302 `draftPlot(goals, review)`
  - 331 `draftPlotStart(el, pl)`
  - 349 `placeNei(near, type)`
  - 356 `leiaTo(pt, buoy, act)`
  - 423 `deepNear(p, maxKm)`
  - 435 `draftToLeia()`
  - 455 `leiaStops()`
  - 460 `leiaCompare()`
- **477** the sea along the route (Ø8, 06.11.2026): the wave height on each leg at the minute the boat is there, as the local forecast gives it
  - 490 `draftSea(tl)`
  - 510 `routeSeaWatch()`
  - 515 `routeSeaDraw()`

## `src/js/ui/03g-planmap.js` (88 linjer)

The operations plan on the chart plotter (Driftsplan 3, DP3-3, 16.11.2026, docs/planer/driftsplan-3.md): «Velg sted i kartet» on

- **1** The operations plan on the chart plotter (Driftsplan 3, DP3-3, 16.11.2026, docs/planer/driftsplan-3.md): «Velg sted i kartet» on
- **54** the chart: a tap sets or moves the ring (03-map.js pointer handlers); nothing is dragged

## `src/js/ui/03c-heat.js` (140 linjer)

---------- the heat map on the chart plotter (cells: core/12-heat.js) ----------

- **1** the heat map on the chart plotter (cells: core/12-heat.js)
  - 29 `heatIndex(v, steps)`
  - 39 `heatImage()`
  - 59 `heatPaint(force)`
  - 83 `heatDrawInto(g, p, ox, oy, k, plain)`
- **88** the box with the instrument, its range, the species and the scale
  - 93 `heatReadout()`
  - 103 `heatTi()`
  - 106 `heatBar(steps)`
  - 115 `heatBox(on)`

## `src/js/ui/03h-radar.js` (291 linjer)

---------- the radar picture on the chart plotter (steg 181; the radar itself: core/12r-radar.js, docs/planer/radar.md) ----------

- **1** the radar picture on the chart plotter (steg 181; the radar itself: core/12r-radar.js, docs/planer/radar.md)
  - 33 `radarShown()`
  - 44 `radarLook(i, p, k)`
  - 49 `radarShadow(b)`
  - 54 `radarHalf(k)`
  - 57 `radarDrawSpoke(i, k, T)`
  - 80 `radarRebuild(p, k, pxk)`
  - 89 `radarRebuildStep(k, m)`
  - 98 `radarWxNeed(p, k, now)`
  - 122 `radarWxSpoke(i, p, k)`
  - 141 `radarRainCol()`
  - 143 `radarWxPaint()`
  - 150 `radarClear()`
  - 153 `radarFrame(now)`
  - 285 `radarPaint()`

## `src/js/ui/03d-setmode.js` (114 linjer)

---------- «Sett ut»: draw the gear on the chart as a line out from the boat, as long as the gear is, and confirm ----------

- **1** «Sett ut»: draw the gear on the chart as a line out from the boat, as long as the gear is, and confirm
  - 12 `setEnd()`
  - 13 `setLabelNow()`
  - 24 `setWhy()`
  - 37 `setWarn()`
  - 43 `setModeStart(c)`
  - 53 `setModeOpen()`
  - 61 `setModeFrame()`
  - 68 `setSvg(u)`
  - 82 `setAim(mp)`
  - 84 `setCount(d)`
  - 88 `renderSetBar()`
  - 103 `setModeEnd(go, stay)`

## `src/js/ui/03i-trawl.js` (74 linjer)

---------- the trawl on the screen (steg 32a, H4a of docs/planer/havsteget-h4-tral.md; the tow itself is core/10f-trawl.js) ----------

- **1** the trawl on the screen (steg 32a, H4a of docs/planer/havsteget-h4-tral.md; the tow itself is core/10f-trawl.js)
  - 11 `trwLine()`
  - 20 `trwSetWhy()`
  - 26 `trwAim()`
  - 31 `trwSetStart()`
  - 33 `trwSetLbl()`
  - 34 `trwSetFig()`
  - 35 `trwSetGo()`
  - 37 `trwBadSvg(u)`
  - 39 `trwSvg(u)`
  - 48 `trwText()`
  - 55 `trwRows(cl)`
  - 62 `trwCard()`
  - 67 `trwPanel()`

## `src/js/ui/03e-miniplot.js` (173 linjer)

---------- the little chart in 3D (the user's wish 02.10.2026) ----------

- **1** the little chart in 3D (the user's wish 02.10.2026)
  - 14 `miniRadius()`
  - 21 `miniBg(c, R, k, W, H, dpr)`
  - 67 `miniStep(until)`
  - 74 `miniFrame(t)`
  - 80 `miniSoundings(g, x0, y0, k, BW, BH, dpr, night)`
  - 94 `miniPaint()`
  - 142 `miniSjv(ctx, X, Y, p, dpr)`
  - 159 `miniDrift(ctx, X, Y, p, dpr)`

## `src/js/ui/03f-search.js` (131 linjer)

Search in the chart plotter (Jonas 09.10.2026: «Kan du bygge inn en søke-knapp i kartplotteren slik at man kan søke opp plasser?

- **1** Search in the chart plotter (Jonas 09.10.2026: «Kan du bygge inn en søke-knapp i kartplotteren slik at man kan søke opp plasser?
  - 9 `srchKind(p)`
  - 21 `srchItems()`
  - 40 `srchPos(s)`
  - 48 `srchFind(q)`
  - 59 `srchEsc(s)`
  - 62 `srchFetch()`
  - 71 `srchRender()`
  - 80 `srchOpen(on)`
  - 98 `srchGo(it)`
  - 102 `srchCard()`
  - 126 `srchSvg(u)`

## `src/js/ui/04-panels-instruments.js` (459 linjer)

---------- estimates ----------

- **1** estimates
  - 2 `estimate()`
- **14** panels
  - 16 `renderTabs()`
  - 19 `setTab(k)`
  - 22 `statusText()`
  - 40 `nextEvent()`
  - 59 `setHtml(el, h)`
- **86** the cod meter (steg 150, K2 of docs/planer/regler-i-klartekst.md; Jonas 25.11.2026, V2 A: shown when it matters). The row is
  - 93 `quotaBar(r)`
  - 98 `quotaTxt(r)`
  - 105 `hudRules()`
  - 108 `hudKvote()`
  - 111 `hudFigures()`
  - 140 `hudShortEv(txt)`
  - 143 `hudBar()`
  - 145 `hudLine3(how)`
  - 188 `hullWarn(b)`
  - 197 `hudGoYard()`
  - 206 `renderHud()`
  - 279 `liveFrac()`
  - 280 `livePose(frac)`
  - 308 `vnoise2(x, y, s)`
  - 314 `microBottom(p, d)`
- **316** instruments: GPS and echo sounder
  - 425 `hudCardOpen(on)`
  - 438 `chartRose(hd)`
  - 450 `hudClasses(stripOn, cardOn)`
  - 454 `hudFold(which)`

## `src/js/ui/05-tattoo-art.js` (184 linjer)

---------- sailors' tattoos: the flash and the seated sailor they go on ----------

- **1** sailors' tattoos: the flash and the seated sailor they go on

## `src/js/ui/05a-itemcard.js` (198 linjer)

The item card (M1 in docs/planer/butikker-og-sponsorer.md, 30.10.2026)

- **1** The item card (M1 in docs/planer/butikker-og-sponsorer.md, 30.10.2026)
- **7** the pictures: 64 × 40, a light sea line under the things that float or stand on deck
- **80** the painted pictures (13.11.2026, Jonas: «skikkelige bilder til alt som selges», gouache, everything but the boats): one atlas,
  - 95 `icAtlas()`
  - 104 `icPic(k)`
- **113** what each thing does, in numbers from the code ([no, en]); the long story is in the Håndboka (ITEM_HB)
  - 156 `icTierLine(k, lv)`
  - 186 `itemCard(o)`

## `src/js/ui/phone/00-shell.js` (77 linjer)

---------- the phone ----------

- **1** the phone
  - 76 `setBadge()`

## `src/js/ui/phone/01-haill-fiske-service.js` (240 linjer)

--- workshop: service, fitting and getting the gear ready, one job after the other while the boat is in port

- **1** workshop: service, fitting and getting the gear ready, one job after the other while the boat is in port
  - 3 `haill()`
- **24** Kaiboden in one window (Jonas 16.11.2026: «ha alle boosters samlet i samme vindu … og heller gjemme bort de man allerede eier»;
  - 32 `kbShop()`
- **90** the tackle shop on the quay: a purchase takes two taps, the second one confirms the price
  - 97 `fiske()`
  - 111 `svcWorn()`
  - 113 `service()`
  - 136 `iceCard()`
  - 153 `jobStrip(aboard)`
  - 174 `jobTick(root, force)`
  - 198 `verksted()`

## `src/js/ui/phone/02-havn-last-agn-ordre.js` (62 linjer)

the old tabs live on as phone apps

  - 2 `havn()`
  - 3 `last()`
- **4** the pages of the dock's drawer (ui/10c-dock.js): the market, the village and the yard in port, the inventory everywhere
  - 5 `lever()`
  - 6 `isApp()`
  - 8 `agn()`
  - 39 `ordPage(key, first)`
  - 54 `oppdrag()`
  - 55 `ordl()`
  - 56 `ordEarlier()`

## `src/js/ui/phone/03-regler.js` (56 linjer)

the Regler app (R3 of the rules plan, 05.10.2026): «Her og nå» answers «can I fish here?» for your boat, gear and target where she is,

  - 8 `ruList(r)`
  - 13 `ruGrid(p, len, H, hand)`
  - 17 `ruChk()`
  - 19 `ruHere()`
  - 27 `ruCheck()`
  - 44 `ruLearn()`
  - 50 `regler()`

## `src/js/ui/phone/04-kvote.js` (194 linjer)

the Kvote app: your quotas, the open group's season, the stocks, and the market for rights (core/03d-quota.js)

- **5** the stages (steg 152, K4 of docs/planer/regler-i-klartekst.md; Jonas 25.11.2026, V1 A: every app stands, what is in them follows
  - 17 `stMer(key, label, html)`
  - 20 `kvote()`
  - 36 `kvLand(H)`
  - 43 `kvFull(H)`
  - 70 `kvTi(H, full)`
  - 81 `kvFullLic(H)`
  - 109 `kvSor()`
  - 122 `kvOpen(H)`
  - 140 `kvStock(H)`
  - 158 `kvReg(H)`

## `src/js/ui/phone/04b-kvotemarked.js` (233 linjer)

Kvotemarkedet: Kvote → Marked (KM3 of docs/planer/kvotemarkedet.md; Jonas 07.11.2026 V1 A–V5 A, valg 15 A 10.11.2026)

- **1** Kvotemarkedet: Kvote → Marked (KM3 of docs/planer/kvotemarkedet.md; Jonas 07.11.2026 V1 A–V5 A, valg 15 A 10.11.2026)
  - 33 `kxQ(it, H)`
  - 36 `kxCommon(H)`
  - 43 `kxCard(Q)`
  - 54 `kxBoats(it)`
  - 58 `kxChoice(key, it, pa)`
  - 69 `kxFacts(it, H)`
  - 78 `kxSheet(Q)`
  - 101 `kxForm(src)`
  - 128 `kxOwn(src, H)`
  - 137 `kxMine(H)`
  - 157 `kxWishCard()`
  - 168 `kxList(kind)`
  - 176 `kxSold(H)`
  - 182 `kvMkt(H)`
  - 193 `kxBoatRow(v)`
  - 200 `kmAct(a, d)`

## `src/js/ui/phone/05-rigg-innst-admin.js` (215 linjer)

the rig: one kind of fishing at a time, chosen in Om bord › Redskap when none of the boat's gear is in the sea (D4, Jonas 13.11.2026:

  - 4 `rigg()`
  - 15 `beholdning()`
  - 30 `crewTab()`
  - 46 `logg()`
  - 69 `fellesskap()`
  - 82 `mixPct(k)`
  - 90 `mixSet(k, pct)`
  - 100 `innstLyd()`
  - 112 `innstGfx()`
  - 141 `innst()`
  - 183 `admin()`

## `src/js/ui/phone/06-render.js` (129 linjer)

D5: where the big phone stands on a tablet, and how wide it is. It leaves the status box and the small chart in sight: beside them

  - 7 `place()`
  - 25 `show(on, a)`
  - 28 `status()`
  - 34 `tickHome()`
  - 46 `pairCards()`
  - 66 `hbTop(key)`
  - 71 `render(quiet)`
  - 78 `shell(a)`
  - 82 `page(a)`
  - 83 `dact(cur, a, d)`
- **89** Trim: more speed for the boat you are aboard for a while (core BOOSTS; Jonas 05.10.2026: sold for real money, the time in game
  - 94 `trim()`
- **110** Skippertak (core/15-energy.js SKIP): an energy drink for real money only, for you and the crews of the whole fleet
  - 114 `skipApp()`

## `src/js/ui/phone/07-patch.js` (2182 linjer)

--- the patch notes: what the latest updates brought, newest first; a new id at the top shows a badge until the app is opened

- **1** the patch notes: what the latest updates brought, newest first; a new id at the top shows a badge until the app is opened
  - 2146 `patchHent()`
  - 2157 `patch()`

## `src/js/ui/phone/08-home-papers-merker.js` (141 linjer)

the home screen (UI 2, U2-6; Jonas 06.11.2026, V6 A and V2 A in docs/planer/ui-2-staaende.md): the clock, the weather and the cash,

  - 7 `home()`
  - 26 `nowCards(na)`
  - 51 `nearHint(kind)`
- **55** the seaman's life: the tattoos you have earned, and the old ways at sea you have heard of
  - 56 `tattoos()`
  - 74 `papBladB()`
  - 79 `papPermit()`
  - 85 `papZlic()`
  - 90 `papKv()`
  - 97 `papBiz()`
  - 105 `fsChip()`
  - 109 `fsCard()`
  - 121 `merker()`
  - 133 `lore()`

## `src/js/ui/phone/09-vaer-post-salg-redning.js` (241 linjer)

--- weather

- **1** weather
  - 2 `sunTimesOld(H)`
  - 3 `vaer()`
- **27** newspaper
  - 29 `post()`
- **35** sales organisation
  - 42 `salg(s)`
- **219** rescue
  - 220 `redning()`
- **240** vessels: my vessel overview and the market

## `src/js/ui/phone/10-fartoy.js` (509 linjer)

- **10** the boat purchase confirmed (28.11.2026, Jonas: «Vi må heller fikse grunnen til at spillere kjøper feil båt og ønsker
  - 24 `ownPickRow(x)`
  - 34 `ownPickLive(e)`
  - 46 `boatMonthly(x, months)`
  - 60 `boatConfirmBox(x, type, months, offer)`
  - 74 `boatBtn(key, attrs, label, x, type, months, cls, dis, offer)`
  - 80 `eqDetail(x, price, ti)`
  - 93 `capDetail(x, price, ti)`
- **98** «Dette endrer seg» (steg 151, K3 of docs/planer/regler-i-klartekst.md): what a purchase changes, from rmBuy (core/03l-room.js),
  - 102 `buyRes(offer)`
  - 105 `buyCard(offer, head, foot)`
  - 131 `buyAsk(offer)`
  - 139 `whyBox(code, ctx)`
  - 150 `whyLine(code)`
  - 165 `goals()`
  - 194 `goalsCard()`
- **199** «Båten og utstyret» (OPP4 of docs/planer/oppgraderinger.md, 07.11.2026; Jonas: «én side for båten og utstyret»: «enig»): every
  - 213 `haulNow(kind)`
  - 217 `haulNow0(kind)`
  - 228 `tierLad(k, pg, fxOf)`
  - 234 `oneLad(k, base, pg, fx, nm)`
  - 297 `ladders()`
  - 314 `kitCard()`
  - 315 `kitCard0()`
- **344** the boat market: tabs for the open group, boats with a closed-group right, the coastal fleet over 11 m and the ocean fleet;
  - 353 `mkCard(k, O)`
  - 357 `market()`
  - 393 `specSecs(k, O)`
  - 417 `sheet(k, O)`
  - 473 `fartoy(tab0)`
- **508** the company: the fleet at a glance and what needs you. The vessel apps work on the vessel picked at the top (default: the one you follow)

## `src/js/ui/phone/11-rederi.js` (95 linjer)

  - 6 `selRow()`
  - 8 `vSummary()`
  - 46 `rederi()`
- **94** equipment

## `src/js/ui/phone/12-utstyr-redskap.js` (282 linjer)

the yard's upgrades (hold, engine, the antifouling coat and the outboard) or the shop's (electronics, haulers, the jigging machine and the clothes)

  - 2 `utstyr(mode)`
- **86** gear: in the sea, aboard (baiting and mending), and the shop
- **87** gear care (core/10b-gearcare.js): the condition of the gear aboard, and what the crew can do about it in port
- **92** a line kind as it stands (Jonas 20.10.2026, tilbakemelding #74: «hva båten har slags fiskeredskaper ombord og hva disse eventuelt er
  - 96 `lineCard(lk, o)`
  - 121 `egnChooser(lk, o)`
  - 153 `autoCard()`
  - 165 `careAboard(inPort, p)`
  - 202 `redskap(tab0)`

## `src/js/ui/phone/13-mannskap-bank-meld.js` (258 linjer)

--- crew

- **1** crew
  - 4 `candidates()`
- **5** the crew, person by person
  - 9 `traitChips(c, all)`
  - 11 `lifeHtml(c)`
  - 17 `errHtml(c)`
  - 25 `laerHtml(c)`
  - 33 `avtHtml(c, lottKv)`
  - 38 `personCard(c, cand)`
  - 45 `bors()`
  - 70 `cevtHtml()`
  - 78 `askCards()`
  - 81 `mannskap()`
- **108** bank (Økonomi 2, Ø1): two tabs, the accounts with the statement, and the year's accounts (core/03-simulation.js book, ACCT)
  - 115 `ledger()`
  - 126 `accounts()`
  - 154 `bank()`
- **207** messages
  - 208 `meld()`
- **215** actions
  - 224 `switchVessel(k)`

## `src/js/ui/phone/13b-nettet.js` (158 linjer)

Nettet and the tackle shop on the quay (M2 in docs/planer/butikker-og-sponsorer.md, Jonas 30.10.2026)

- **1** Nettet and the tackle shop on the quay (M2 in docs/planer/butikker-og-sponsorer.md, Jonas 30.10.2026)
- **6** the keeper: a name per shop (Finnsnes keeps Solveig, who met you on the first trip), a line by what is going on, in the dialect
  - 9 `shopMem(pt)`
  - 11 `shopBought(no, en)`
  - 12 `keeperLine(pt)`
- **26** what the boat needs now, from her own state: each a chip that takes you to its card
  - 27 `buyList()`
  - 44 `shopTop(cur)`
- **64** fetching a reservation: the same purchase as over the counter; null when it went, else why not (a string)
  - 68 `equipTry(k)`
  - 70 `equipBuy(k)`
  - 94 `clothBuy(k)`
  - 101 `pickTake(o)`
- **113** the Net: the bookmarks, and the web shop
  - 115 `nett()`
  - 127 `netShopPage()`

## `src/js/ui/phone/13c-megler.js` (295 linjer)

Kystmegleren: boats players sell to each other (B1–B8 in docs/planer/etter-tonys-test.md, Jonas 07.11.2026; EAFC's auction house)

- **1** Kystmegleren: boats players sell to each other (B1–B8 in docs/planer/etter-tonys-test.md, Jonas 07.11.2026; EAFC's auction house)
  - 19 `mbLeftTxt(ms)`
  - 33 `mgNear(Q)`
  - 35 `mgCard(Q)`
  - 67 `mbKeepOf(v)`
  - 72 `mgOwnRow(v, quick)`
  - 93 `mbForm(v)`
  - 118 `megler()`
  - 141 `mgWishCard()`
  - 150 `mgSheet(Q)`
- **193** KM4: «Flytt hjemmelen til …» (Rederi «⋯», and the free rights under the fleet). mlSel = {vid} a boat's right or {key} a free right
  - 195 `mlSrc()`
  - 196 `mbLicSheet()`
  - 221 `mbMoveBtn(v)`
  - 223 `mbFreeCard()`
  - 234 `tiLicRow(k, lic)`
  - 241 `mgHere()`
  - 249 `mgAfter(key, okNo, okEn)`
  - 251 `mgAct(a, d)`

## `src/js/ui/phone/14-act.js` (488 linjer)

  - 6 `repayStore()`
  - 9 `act(a, d)`
  - 18 `navPush(a)`
- **21** the receipt after a buy for kroner (Jonas 06.11.2026, Tony's test: «Det skal ikke være tvil om et kjøp er gjennomført»): one
  - 27 `ownedTxt(w, s)`
  - 42 `receipt(nm, w, s)`
  - 52 `act0(a, d)`

## `src/js/ui/05b-work.js` (289 linjer)

the Mannskap page in the drawer (once «Arbeid»): the samhold on top, «På dekk nå» as chips of who stands where, and one card per

- **1** the Mannskap page in the drawer (once «Arbeid»): the samhold on top, «På dekk nå» as chips of who stands where, and one card per
- **40** «På dekk nå» (Jonas 23.10.2026: brikker): who stands where, nothing to tap, and in one line what waits on deck
- **100** the orders (Mannskapsstyring S4, docs/planer/mannskapsstyring.md; the core: core/13-work.js POST_ST, postOf, ordRest, core/04-crew.js
  - 243 `lagCardHtml()`
  - 257 `energyUi()`

## `src/js/ui/05d-plan2.js` (360 linjer)

The operations plan's page (the Drift app; phone/06-render.js, 14-act.js). Driftsplan 3 since DP3-3 (16.11.2026,

- **1** The operations plan's page (the Drift app; phone/06-render.js, 14-act.js). Driftsplan 3 since DP3-3 (16.11.2026,
- **29** Nå: the step she is on and when it ends, what she waits for and until when, or why she stopped
- **61** the day: today's as the engine follows it (with «← nå»), or the next as planDay reckons it from the answers
- **90** Driftsplan 3 (DP3-3, 16.11.2026, docs/planer/driftsplan-3.md): two choices, Sted and Redskap (Jonas 16.11.2026: «Spilleren [får]
- **199** the top: Start or Pause, Nå, and the button that fixes a stop
- **218** the statistics (R9): today, the last seven days, and all
- **245** the page

## `src/js/ui/05e-merker.js` (98 linjer)

---------- Merker: what the player sees of «Første uke på sjøen» and the long badges (core/09f-merker.js) ----------

- **1** Merker: what the player sees of «Første uke på sjøen» and the long badges (core/09f-merker.js)
  - 9 `achShow(fresh)`
  - 24 `achPump()`
  - 37 `achWhenFree(f)`
  - 38 `achCard(title, lead, items)`
  - 50 `achChapterCard(ch)`
- **59** the Merker app's pages (ui/05-phone.js merker)
  - 60 `achWeek()`
  - 81 `achLong()`
  - 92 `achChip()`

## `src/js/ui/05f-turer.js` (270 linjer)

---------- Turoppdrag in the Oppdrag app (core/09g-turer.js): the board made from where the boat is, and the missions taken ----------

- **1** Turoppdrag in the Oppdrag app (core/09g-turer.js): the board made from where the boat is, and the missions taken
  - 7 `turCard(m, act, det)`
  - 60 `turAskCards()`
  - 75 `turPage()`
  - 96 `turGo(id)`
  - 110 `turSail(end, toPort, o = {})`
  - 135 `turStyr(b, goal, o, wait, L0)`
  - 145 `turLater(pl, o, L0)`
  - 148 `turSvg(u, inV)`
- **162** the measuring board (Havforskningsinstituttet's sample, core turProveFish): each fish lies with its snout against the board's
  - 184 `turMeasure(id)`
- **249** the lighthouse picture: the shutter shows within 3 km of the lighthouse while the 3D view is up; without it the card's button
  - 253 `turFotoKeep(id, img)`
  - 254 `turFotoSrc(id)`
  - 255 `turFotoUi()`
  - 261 `turFotoShoot(id)`

## `src/js/ui/05g-press.js` (86 linjer)

---------- Kystposten on the phone (core/09h-press.js): the front page and the local tab, a story to read on, the unread count on

- **1** Kystposten on the phone (core/09h-press.js): the front page and the local tab, a story to read on, the unread count on
  - 8 `pressImg(s, small)`
  - 15 `pressPage(local)`
  - 28 `pressArticle(s)`
  - 34 `pressFind(key)`
  - 36 `pressNotify(s)`
  - 43 `pressFlush()`
  - 54 `pressFetch(force)`
  - 70 `pressSkreiFetch()`
  - 80 `pressKvoteFetch()`
  - 85 `pressStart()`

## `src/js/ui/05h-kystkart.js` (91 linjer)

---------- Kystkartet: the collection on one chart (core/09m-kystkart.js; docs/planer/oppdrag-2.md K2) ----------

- **1** Kystkartet: the collection on one chart (core/09m-kystkart.js; docs/planer/oppdrag-2.md K2)
  - 10 `kkGeo()`
  - 24 `kkChartSvg()`
  - 37 `kkRows(c)`
  - 45 `kkTab()`
- **60** the same marks over the chart plotter (03-map.js renderStatic)
  - 61 `kkSvg(u, inV)`
  - 75 `kkBar()`
  - 84 `kkChart(on)`

## `src/js/ui/05i-ukas.js` (113 linjer)

---------- Ukas fangst: the Sunday card (core/09n-ukas.js; docs/planer/oppdrag-2.md U1) ----------

- **1** Ukas fangst: the Sunday card (core/09n-ukas.js; docs/planer/oppdrag-2.md U1)
  - 13 `ukeEvents(w)`
  - 21 `ukeLines(w)`
  - 41 `ukeDates(w)`
  - 43 `ukeHtml(w)`
  - 50 `ukeShow(w)`
  - 54 `ukeBind(w)`
  - 55 `ukeRedraw()`
  - 60 `ukeTick()`
  - 69 `ukeSesongCard(H)`
- **75** the picture: the card drawn on a canvas, 1080 x 1350, shared as a file or saved
  - 76 `ukeCanvas(w)`
  - 98 `ukeLogo()`
  - 103 `ukeShare(w)`

## `src/js/ui/05j-catchfeed.js` (82 linjer)

---------- «Kystlys» U4: the catch as it comes over the rail (docs/planer/ui-redesign.md, 04.11.2026) ----------

- **1** «Kystlys» U4: the catch as it comes over the rail (docs/planer/ui-redesign.md, 04.11.2026)
  - 80 `catchFeed(sp, kg, who)`
  - 81 `catchRec(sp, kg)`

## `src/js/ui/05k-ordbok.js` (100 linjer)

---------- Ordboka: the trade's words explained where they stand (UI-redesign U10, grep 6) ----------

- **1** Ordboka: the trade's words explained where they stand (UI-redesign U10, grep 6)
  - 55 `ordbok(root)`
  - 71 `ordTip(el, head, text)`

## `src/js/ui/05l-kapplop.js` (234 linjer)

---------- Kappløpet on the screen (KL2, steg 117; docs/planer/kapplop.md KL2; the rules are in core/09o-kapplop.js) ----------

- **1** Kappløpet on the screen (KL2, steg 117; docs/planer/kapplop.md KL2; the rules are in core/09o-kapplop.js)
  - 24 `lopClock()`
- **41** the tab
  - 42 `lopPage()`
  - 86 `lopBoard(cls0, wk)`
  - 107 `lopButtons(r, mine)`
  - 121 `lopTaskCard(m)`
  - 145 `lopReg()`
  - 147 `lopQuit()`
  - 154 `lopGo()`
- **160** the course in the chart, while she is registered: the checkpoints with their names, the finish line, and the legs as thin
  - 165 `lopLegWay(r, j)`
  - 170 `lopSvg(u, inV)`
- **188** the card at a checkpoint and at the finish (once each; a checkpoint passed with the game closed shows when it opens, within a day)
  - 189 `lopUi()`
  - 198 `lopCpHtml(r)`
  - 205 `lopGoalHtml(e)`
  - 212 `lopPop(inner)`
- **221** the card in the Sesong app: the race this week and your best time (the board for everyone is KL3)
  - 222 `lopSeasonCard()`

## `src/js/ui/06-logbook.js` (117 linjer)

---------- deck log ----------

- **1** deck log
  - 7 `longDate(day)`

## `src/js/ui/06b-book-tabs.js` (70 linjer)

---------- the deck log's other tab: the sales (D4, 14.11.2026: the tabs for seasons, events and gear went out, Jonas 13.11.2026) ----------

- **1** the deck log's other tab: the sales (D4, 14.11.2026: the tabs for seasons, events and gear went out, Jonas 13.11.2026)
- **9** sales: the landing notes, one to a page
  - 10 `bookSales()`
  - 62 `gearLogEntry(s)`
  - 66 `bookTabPages(t, spread)`

## `src/js/ui/06c-notebook.js` (44 linjer)

Father's naust: setting it to rights and the trophy wall (core/07c-naust.js, core/09b-records.js)

- **1** Father's naust: setting it to rights and the trophy wall (core/07c-naust.js, core/09b-records.js)

## `src/js/ui/06d-season-folk.js` (134 linjer)

the phone's Sesong and Folk apps (05.10.2026; the rules are in core/09c-seasons.js and core/09d-folk.js)

- **1** the phone's Sesong and Folk apps (05.10.2026; the rules are in core/09c-seasons.js and core/09d-folk.js)

## `src/js/ui/06e-feedback.js` (319 linjer)

Tilbakemelding: the players' feedback on the phone (05.10.2026)

- **1** Tilbakemelding: the players' feedback on the phone (05.10.2026)

## `src/js/ui/06f-fishguide.js` (397 linjer)

the phone's Fiskeguide app (08.10.2026; Jonas: «en intuitiv app til telefonen der spillere kan gå inn å lese kjapt om hvor de burde

- **1** the phone's Fiskeguide app (08.10.2026; Jonas: «en intuitiv app til telefonen der spillere kan gå inn å lese kjapt om hvor de burde
- **128** the gear (20.10.2026: read from the model, as it fishes): how much each takes of the species against the plain jig (1). The jig
- **160** the month view
- **186** the year view
- **194** the species card
- **253** the gear (FG1, 29.11.2026; Jonas: «fiskeguiden mye mer detaljert slik at den faktisk forteller hvordan utstyr brukes og til

## `src/js/ui/07-guide.js` (501 linjer)

  - 1 `renderClock()`
  - 10 `mottakShut()`
  - 11 `chartMode()`
  - 13 `chartNight()`
  - 15 `echoSettings()`
  - 30 `chartSettings()`
  - 43 `panelRoute()`
  - 123 `echoSvg()`
  - 142 `panelFish()`
  - 178 `gutToggle(b)`
  - 185 `valueEst(x)`
  - 190 `panelHold()`
  - 222 `fcChart()`
  - 236 `panelWx()`
  - 268 `landText(short)`
  - 281 `deckText(short)`
  - 301 `quayText(short)`
  - 307 `panelPort()`
  - 337 `portSlip()`
  - 430 `landWarn(p)`
  - 456 `landQText(short)`
  - 464 `landQOthers()`
  - 473 `landPage()`
  - 490 `panelLog()`
  - 495 `renderPanel()`
  - 499 `panelBusy()`

## `src/js/ui/07b-first-trip.js` (395 linjer)

---------- «Første tur»: the guided first trip every new player goes through ----------

- **1** «Første tur»: the guided first trip every new player goes through
  - 16 `tutAt()`
  - 25 `tutEv(k, settle)`
  - 30 `tutLoadEv(room)`
  - 33 `tutFishEv()`
  - 35 `tutMark(k)`
  - 36 `tutSettle(k)`
  - 42 `tutFieldWp(list)`
  - 49 `tutCast(o, rest)`
  - 56 `dockApp(menu, item, page, inner)`
  - 61 `phoneApp(app, inner)`
  - 73 `tutNaustTry()`
  - 80 `tutIntroGo()`
  - 164 `tutAdrift()`
  - 179 `tutDriftTip(d)`
  - 196 `tutStartWhy()`
  - 209 `tutTip(st)`
  - 233 `tutLogin(T0)`
  - 239 `guestLoginSaved(src)`
  - 250 `guestInTick()`
  - 271 `tutReveal(el)`
  - 277 `tutRect(T0)`
  - 283 `tutStep()`
  - 294 `tutNormKg(sale)`
  - 300 `tutFinish()`
  - 301 `tutScrollSlip()`
  - 304 `tutAllow(what)`
  - 322 `tutView(st)`
  - 340 `tutUpdate()`
  - 364 `tipPlace(txt, T0, o)`
  - 389 `tipToast()`

## `src/js/ui/07c-handbook.js` (331 linjer)

Håndboka: chapters 2–6 of the on-boarding as drips, and the app that keeps every tip (docs/onboarding.md 3–4, Jonas 09–10.10.2026)

- **1** Håndboka: chapters 2–6 of the on-boarding as drips, and the app that keeps every tip (docs/onboarding.md 3–4, Jonas 09–10.10.2026)
  - 10 `hbState()`
  - 172 `hbPick()`
  - 179 `hbEv(id, how)`
  - 180 `hbDone(id)`
  - 181 `hbSkip(ch, id)`
  - 183 `hbReady()`
- **185** what the phone shows (Onboarding 2, O5, V7 A, 27.10.2026)
  - 194 `appShown(id)`
  - 201 `appUnlock(id)`
  - 203 `appSeen(id)`
  - 206 `hbFishingPoint()`
  - 216 `hbRouteChoice(w)`
  - 236 `hbUpdate()`

## `src/js/ui/07d-oppslag.js` (227 linjer)

The handbook's pages in the game (OV1–OV2, 14.12.2026, docs/planer/handbok-oppslagsverk.md)

- **1** The handbook's pages in the game (OV1–OV2, 14.12.2026, docs/planer/handbok-oppslagsverk.md)
- **49** the search (OV2). The words of the search, without the small ones, each matched against the words of a page: the title counts
- **148** one page as HTML, by its type: a fakta page as it is written, sideomside with the table first, veivalg with each way (a

## `src/js/ui/07e-hjelpknapp.js` (126 linjer)

«?» i hver meny (steg 244, OV5 i docs/planer/handbok-oppslagsverk.md, sak #629; Magnus 14.12.2026)

- **1** «?» i hver meny (steg 244, OV5 i docs/planer/handbok-oppslagsverk.md, sak #629; Magnus 14.12.2026)
- **58** the surfaces without a head (OV8, steg 249). The «?» for one of FLATER ('' for anything else): the same button as a menu's,
- **85** «Hvorfor?» by the refusals and the deductions, and «Les mer» in Ordboka (OV5, steg 244, 14.12.2026; docs/planer/handbok-oppslagsverk.md,

## `src/js/ui/10g-wardrobe.js` (201 linjer)

Garderoben: the player changes how his figure looks (Jonas 10.10.2026)

- **1** Garderoben: the player changes how his figure looks (Jonas 10.10.2026)
- **22** the right-hand side: what the current tab offers
- **62** the little renderer

## `src/js/ui/08-actions.js` (658 linjer)

actions

  - 8 `autonavLeg(w)`
  - 14 `autonavLegAt(D, i)`
  - 19 `jobsHold()`
  - 30 `routeRest(skip)`
  - 35 `routeKeep(rest)`
  - 41 `doAct(el, checkedPlot)`
  - 146 `panelInput(e)`
  - 152 `panelChange(e)`
  - 175 `sell()`
- **365** modal
  - 367 `modal(html)`
  - 376 `boatUnnamed()`
  - 377 `boatChristen(nm)`
  - 385 `boatChristenAsk(nm, bad, done)`
  - 389 `showIntro(namesOnly)`
- **407** «Mens du var borte» (Jonas 07.10.2026: «en følelse av instant-belønning»)
  - 417 `awayStart(mins, realMs)`
  - 422 `awayEnd()`
  - 423 `showAway(A)`
- **485** time
  - 496 `simMin(left)`
  - 497 `playMinutes(n, away, ms)`
  - 501 `catchUp(realMs, ms)`
  - 516 `tick()`
  - 561 `deliverOrder()`
- **573** chrome
  - 574 `applyLang()`
- **587** screens: full-screen 3D, or the chart plotter for route planning
  - 588 `setBodyView(v3d)`
  - 595 `openPlotter()`
  - 600 `plotSetRender()`
  - 604 `plotSetOpen(on)`
  - 620 `camTurnSign(e)`
  - 650 `kinoUi()`

## `src/js/ui/08b-letter.js` (142 linjer)

---------- the opening: the letter from Father ----------

- **1** the opening: the letter from Father
  - 28 `letterPic(k)`
  - 32 `letterSound(kind)`
  - 47 `letterMark(k)`
  - 53 `guestLoginBtn(id, css)`
  - 57 `showLetter(done)`

## `src/js/ui/08c-start.js` (204 linjer)

«Hvor står fars naust?»: where a new game starts (05.10.2026)

- **1** «Hvor står fars naust?»: where a new game starts (05.10.2026)
  - 26 `startInfo(pt)`
  - 50 `startSeaMax(q, H0)`
  - 52 `startRing(pt)`
  - 53 `startWx(pt, H0)`
  - 61 `showStart(done)`
  - 147 `tutMixAt(q, H, len, land)`
  - 158 `tutFieldNear(pt, land, skip)`
  - 182 `chooseStart(pt, onProgress)`

## `src/js/ui/09-hand-fishing.js` (87 linjer)

---------- fishing by hand: jig, strike on the bite, reel without snapping the line ----------

- **1** fishing by hand: jig, strike on the bite, reel without snapping the line

## `src/js/ui/09a-rom.js` (71 linjer)

---------- rooms as photographs: Father's naust and the pub (steg 321 and 329, docs/planer/bygg-2.md) ----------

- **1** rooms as photographs: Father's naust and the pub (steg 321 and 329, docs/planer/bygg-2.md)

## `src/js/ui/09b-pub.js` (1147 linjer)

---------- the pub in 3D: a stool at the bar, seen in first person (Jonas 08.10.2026) ----------

- **1** the pub in 3D: a stool at the bar, seen in first person (Jonas 08.10.2026)
- **41** the model: the GLB as it is (positions as 16-bit, colours as bytes), straight into the GPU
- **284** matrices (column-major)
- **296** a frame
- **367** the other players in the pub (Puben 2 P2, 02.12.2026; Jonas: «se hverandre i puben med navn over figuren», V4 A: the
- **387** what the game paints on the room's walls (Puben 2 P5, steg 195): «Kveldens skrøne» and the live quiz
- **500** the card table (Puben 2 P3, steg 194): she sits in its third chair (SEATS[1]) and the cards lie on the table
- **604** the people in the room (Puben 2 P1, steg 193; Jonas 02.12.2026: «Folkene der inne må ha samme nye modellene som i #folk2»)
- **860** what can be tapped
- **892** the panels
- **963** the bartender: the evening's talk in the place's dialect, and a round for the crew
- **988** the old hand at the bar with the echo sounder's news (tilbakemelding #58; Jonas 09.10.2026: «i puben 1 gang per spilldøgn»)
- **1046** the notice board: Kystposten, the week's best, the trips
- **1057** the round table: the hands looking for a berth (the crew exchange)
- **1064** the top bar
- **1092** open and close

## `src/js/ui/09c-naust3d.js` (348 linjer)

---------- Father's naust in 3D: the trophy wall with the biggest fish of each species (Jonas 09.10.2026) ----------

- **1** Father's naust in 3D: the trophy wall with the biggest fish of each species (Jonas 09.10.2026)
- **18** the model, as the pub reads it
- **108** matrices (column-major)
- **121** a frame
- **201** what can be tapped
- **237** the panels
- **289** the top bar, open and close

## `src/js/ui/09c-pubsoc.js` (483 linjer)

---------- the pub's social side (ui/09b-pub.js; supabase/migrations/20261009120000_pub.sql) ----------

- **1** the pub's social side (ui/09b-pub.js; supabase/migrations/20261009120000_pub.sql)
- **11** who is here tonight: the players' boats lying in this harbour
- **63** a round on everyone in the pub (Puben 2 P5, punkt 2, steg 195; docs/planer/puben-2.md «P5»)
- **96** «Kveldens skrøne» (Puben 2 P5, punkt 1, steg 195; 20261204140000_pub_midtpunkt.sql)
- **155** the harbour's fiskarlag
- **201** the week's quiz: five questions from the bank, the same for everyone in a game week
- **268** the live quiz on Friday evening (Puben 2 P5, punkt 3, steg 195; 20261204140000_pub_midtpunkt.sql)
- **378** the pub's chat (Jonas 03.12.2026: «Tenker puben må ha en fysisk chat der spillere kan snakke sammen», «Fritekst nå»;

## `src/js/ui/09d-poker.js` (524 linjer)

---------- the card table in the pub: Texas hold'em against the bygd's card players (Puben 2 P3, steg 194; docs/planer/puben-2.md) ----------

- **1** the card table in the pub: Texas hold'em against the bygd's card players (Puben 2 P3, steg 194; docs/planer/puben-2.md)
- **73** the money
- **99** a hand
- **145** sitting down and getting up
- **215** the table with other players, in the database (Puben 2 P4, steg 196)
- **363** the screen: the two at the top, her cards and the buttons at the bottom (in the thumb's reach), all 48 px or more
- **421** the database's table on the screen: the others round it from her left, the pot and the board, her cards and the buttons

## `src/js/ui/10-rod-acts.js` (127 linjer)

---------- the jig game: jigging by hand yourself, and the buttons and hooks around it ----------

- **1** the jig game: jigging by hand yourself, and the buttons and hooks around it
  - 110 `msgAskOpen(m)`
  - 115 `toastAsk(text, label, go)`
  - 125 `refreshAll()`

## `src/js/ui/10-gear-ui.js` (256 linjer)

passive gear on screen: the action bar, the fish panel, the chart and the route

- **1** passive gear on screen: the action bar, the fish panel, the chart and the route
  - 10 `setState(s)`
- **17** the bait as the player sees it (Jonas 20.10.2026, after tilbakemelding #74: «det må gjøres mer intuitivt hva båten har slags
  - 29 `tubState(lk)`
  - 38 `tubsHtml(lk)`
  - 46 `tubWords(st)`
  - 51 `tubLegend(lk)`
  - 58 `setBaitTxt(s)`
  - 64 `setWhat(s)`
  - 72 `setLabel(s, short)`
  - 79 `setChoices(all)`
  - 108 `gopText()`
  - 120 `gearActs(LS)`
  - 143 `jigSets()`
  - 153 `gearPanel()`
  - 174 `gearSvg(u)`
  - 200 `otherGearHit(p, r)`
  - 201 `otherGearCard(s)`
  - 209 `gearHit(p, r)`
  - 211 `buoyStandoff(s, e)`
  - 216 `gearTap(hit)`
  - 228 `wpActOptions(w)`
  - 234 `wpActLabel(a)`
  - 240 `wpActCycle(w)`
  - 245 `gearDoAct(act, el)`

## `src/js/ui/10c-dock.js` (665 linjer)

---------- the dock: round buttons along the bottom that follow what the boat is doing, and the drawer at the side ----------

- **1** the dock: round buttons along the bottom that follow what the boat is doing, and the drawer at the side
- **448** the drawer
- **571** the calm (UI 2, U2-4, 07.11.2026; docs/planer/ui-2-staaende.md 4.5, Jonas' V8 A 06.11.2026)
  - 638 `renderActs()`
  - 651 `showroomTick()`

## `src/js/ui/10d-helm.js` (87 linjer)

THE HELM ON THE SCREEN (core/16-helm.js; the user's wish 03.10.2026; the telegraph and the wheel, S3 of docs/planer/styr-selv.md)

- **1** THE HELM ON THE SCREEN (core/16-helm.js; the user's wish 03.10.2026; the telegraph and the wheel, S3 of docs/planer/styr-selv.md)

## `src/js/ui/10e-sound.js` (453 linjer)

SOUND (the user's wish 03.10.2026)

- **1** SOUND (the user's wish 03.10.2026)
- **102** inside Father's naust (Jonas 09.10.2026: «Kjør på med lyd i naustet»; ui/09c-naust3d.js)
- **161** the music (Jonas 05.10.2026: «rolig ambient instrumentaler som svak stemning i bakgrunnen. Må kunne skrus av i innstillinger»)
- **338** the whistle and the bell (Ø11.2; sjøveisreglene FOR-1975-12-01-5 rules 32-35 and vedlegg III, read 06.11.2026)

## `src/js/ui/10e-wake.js` (25 linjer)

---- the screen kept on while the game is shown (01.12.2026, a player on Discord: «Aktivere slik at skjermen alltid er på når spillet

- **1** the screen kept on while the game is shown (01.12.2026, a player on Discord: «Aktivere slik at skjermen alltid er på når spillet
  - 8 `wakeOn()`
  - 9 `wakeGet()`
  - 20 `wakeDrop()`
  - 21 `wakeSet(on)`

## `src/js/ui/10f-cloud.js` (2385 linjer)

THE CLOUD (04.10.2026; docs/lansering.md E and F)

- **1** THE CLOUD (04.10.2026; docs/lansering.md E and F)
  - 11 `cloudChannel()`
  - 12 `cloudCfg(raw, host, ch)`
  - 20 `cloudOn()`
  - 28 `adminOk()`
  - 30 `pubHost()`
  - 34 `cloudS()`
  - 44 `cloudGpu()`
  - 51 `cloudDev()`
  - 58 `cloudMeta()`
- **75** talking to Supabase
  - 77 `cloudToken(force)`
- **79** the sign-in lost while the game runs (02.12.2026)
  - 93 `cloudLost(why)`
  - 101 `cloudLostShow()`
  - 114 `cloudRelog()`
- **118** guests (06.10.2026; Jonas: «nye brukere ikke trenger å logge inn til å starte med», the account after the third landing)
  - 131 `refClaim()`
  - 154 `lagLinkClaim()`
  - 171 `refLoad()`
  - 177 `refShare()`
  - 186 `refRow()`
  - 197 `guestGet()`
  - 198 `guestAuth(path, body)`
  - 206 `guestToken(force)`
  - 214 `guestStart()`
  - 234 `rpcFail(fn)`
  - 235 `cloudRpc(fn, args, opt)`
- **279** the gate: before the game starts
  - 280 `cloudGateShow(html)`
  - 288 `cloudGateHide()`
  - 292 `worldSync()`
- **297** the sign-in and the account asked beside the map (25.12.2026; docs/systemer/skyen-og-felles-verden.md)
  - 305 `cloudAuth()`
  - 312 `cloudWarm()`
  - 325 `cloudGate()`
  - 326 `cloudGateGo()`
- **416** the account could not be read (steg 197, issue #379)
  - 418 `cloudWhy(e)`
  - 437 `cloudRenewGate()`
  - 445 `cloudStartFail(e)`
  - 460 `syncBanner()`
  - 493 `syncFullText(behind)`
  - 511 `cloudUnsureNow(e, at)`
  - 516 `cloudRecheckLoop()`
  - 523 `syncBannerPlace(b)`
  - 533 `cloudRecheck()`
  - 554 `cloudSide(raw, kind)`
  - 574 `cloudKeepCloud()`
  - 585 `cloudPick(here, cloud, opt)`
- **620** after the start: hooks, measurements, the save
  - 621 `cloudStart()`
  - 687 `termsNote(tries)`
  - 705 `cloudAsk()`
  - 725 `cloudLands()`
  - 736 `cloudConsent(yes, by, cc)`
  - 744 `cloudBegin()`
  - 757 `cloudEv(k, d)`
  - 758 `cloudFlush(end)`
- **767** the errors (04.10.2026; caught everywhere since 02.11.2026, js/errtrap.js)
  - 778 `srcMapStr(s)`
  - 791 `errNoise(msg)`
  - 800 `errSporOf(kind, msg)`
  - 807 `errWithSpor(stack, spor)`
  - 818 `errOp(e, msg, op, step, local = 'unknown', cloud = 'unknown', size)`
  - 837 `cloudErr(msg, src, stack, kind, opt)`
  - 851 `errSend(e)`
  - 856 `errStored()`
  - 857 `errQueue()`
  - 858 `errKeep(list)`
  - 864 `errFlush()`
  - 888 `errStart()`
- **900** a page that stops or stands still while it is on the screen
  - 917 `aliveRead()`
  - 918 `aliveBeat(gone)`
  - 931 `aliveCheck()`
  - 967 `hangWatch()`
- **984** the save between devices (05.10.2026; supabase/migrations/20261005200000_save_sync.sql)
  - 991 `syncGet()`
  - 1001 `aheadGet()`
  - 1002 `aheadSet(on)`
  - 1004 `transferMark(key, value)`
  - 1015 `passState()`
  - 1024 `passSet(on, unsafe)`
  - 1030 `cloudEvLater(k, d)`
  - 1031 `syncSet(rev, at, rv, sq, mk)`
  - 1038 `deviceId()`
  - 1042 `deviceName()`
  - 1047 `cloudCurrent()`
  - 1050 `cloudRefreshStatus()`
  - 1060 `cloudStatus(s)`
  - 1061 `cloudStatusText()`
  - 1094 `saveSum(o)`
  - 1119 `sumText(m, clock, plain = false)`
  - 1130 `cloudKeptNote(where)`
  - 1135 `cloudLocalCopy(raw, prepare)`
  - 1143 `cloudSideRetry(copy)`
  - 1171 `cloudTake(cs, copy, decoded)`
  - 1195 `acctCheck(lo, sync)`
  - 1218 `cloudSync(cs)`
  - 1309 `cloudBehindClock()`
  - 1318 `cloudBehind(failed, e)`
  - 1331 `cloudSaveSoon(closing, manual)`
- **1412** a save when something has happened (25.12.2026; K1 in docs/planer/database-last.md, V1 A Jonas 06.12.2026)
  - 1421 `cloudTick()`
  - 1432 `cloudMark(o)`
  - 1446 `cloudSoon(ms)`
- **1447** one device at a time (13.10.2026, supabase/migrations/20261013120000_active.sql)
  - 1457 `cloudFp()`
  - 1458 `cloudClaim(wait)`
  - 1484 `cloudBeat(now)`
  - 1500 `cloudWake()`
  - 1507 `sendHandoff(h)`
  - 1523 `cloudPassed(h)`
  - 1551 `cloudHeldShow(h, result, changed)`
  - 1589 `transferRevision(rev)`
  - 1602 `transferChoice(title, detail, allow, compare)`
  - 1611 `transferHead(rev)`
  - 1617 `transferSummary(o, at)`
  - 1625 `transferPick(local, account, cs)`
  - 1639 `transferBackup(raw, damaged = false, signedOut = false)`
  - 1678 `transferResolve(cs, decoded, raw)`
  - 1716 `cloudReceive(live, now)`
  - 1815 `cloudPlayHere()`
  - 1829 `cloudCheckHead()`
  - 1838 `cloudConflict(cl, moved)`
  - 1914 `cloudLogout(anyway)`
  - 1936 `cloudWipe()`
  - 1946 `cloudOutAsk()`
  - 1959 `cloudHist()`
  - 1967 `cloudRestore(id)`
- **1998** what is measured: the game's own functions, wrapped once they are all defined
  - 1999 `cloudHooks()`
- **2030** the account card in Settings
  - 2031 `cloudCard()`
  - 2056 `histRows()`
  - 2074 `cloudAccountDel()`
  - 2085 `cloudMediaDel()`
  - 2091 `cloudAct(a, d)`
- **2129** registering, for a guest: in the game's own words, never a wall before the third landing
  - 2145 `guestHave()`
  - 2151 `guestAsk(why)`
  - 2176 `guestAskOld(why)`
  - 2195 `guestOldStart()`
  - 2204 `nameWhy(v)`
  - 2221 `namesKept()`
  - 2222 `namesKeep(o)`
  - 2224 `namesApply()`
  - 2232 `nameTake(n, quiet)`
  - 2242 `nameCheck()`
  - 2263 `nameSuggest()`
  - 2272 `nameAsk(why, reason)`
  - 2301 `guestOpenAsk()`
  - 2311 `boatNameAsk(nm, ok, bad)`
  - 2324 `nameNudge(force)`
  - 2342 `guestNudge(step)`
  - 2354 `guestLogin(src)`
  - 2360 `guestRegister(signIn)`
  - 2379 `guestGift()`

## `src/js/ui/10g-push.js` (221 linjer)

PUSH NOTIFICATIONS (05.10.2026, the list's 9: «Push-varsler i appen»; supabase/migrations/20261005120000_push.sql and

- **1** PUSH NOTIFICATIONS (05.10.2026, the list's 9: «Push-varsler i appen»; supabase/migrations/20261005120000_push.sql and
  - 30 `pushHas()`
  - 32 `pushKey()`
  - 39 `pushOn()`
  - 53 `pushOff()`
  - 63 `pushAuto()`
  - 66 `pushAsk()`
  - 78 `pushItems(now)`
  - 184 `pushPlan(away, again)`
  - 197 `pushStart()`
  - 205 `pushCardRow()`
  - 212 `pushCatToggle(k)`
  - 217 `pushToggle()`

## `src/js/ui/10h-world.js` (514 linjer)

---------- the shared world V3: the other players' boats (05.10.2026; supabase/migrations/20261005220000_presence.sql) ----------

- **1** the shared world V3: the other players' boats (05.10.2026; supabase/migrations/20261005220000_presence.sql)
  - 14 `worldSig()`
  - 21 `pw2Rows(list)`
  - 25 `worldTick(timed)`
  - 70 `gearSync(now)`
  - 88 `peerLogo(hid, ver)`
- **98** the shared world V2 (05.10.2026; core/03-simulation.js WSH): one sea, one quota and one market. Every ten minutes, and soon
  - 107 `worldShare()`
- **134** the flag on the leaderboard (CB4, steg 236, supabase/migrations/20261214200000_cb4_felles.sql): the player may show the country as
  - 147 `flagName(cc, lang)`
  - 151 `flagSet(cc)`
  - 153 `flagSeen(d)`
  - 158 `flagSync()`
- **167** the leaderboards (05.10.2026; Salgslaget → Toppliste; supabase/migrations/20261006020000_toplist.sql): the players of the whole
  - 182 `worldTop(w, grp, kind, mo)`
  - 230 `worldTopMoreOk(e)`
  - 234 `worldTopMore(e)`
  - 248 `worldTopWatch(e)`
  - 260 `bygdeTop(w)`
  - 273 `evTop(ev, y)`
  - 284 `evCloseTick()`
- **290** the race Lindesnes–Nordkapp in the cloud (KL3, steg 118; supabase/migrations/20261113200000_kapplop.sql, core/09o-kapplop.js)
  - 297 `lopSync()`
  - 332 `lopTop(wk)`
- **342** the real-time relay (Ø16, S2 in docs/planer/sanntid-posisjoner.md, 05.11.2026; Jonas «kjør på» 03.11.2026: «like smooth som når
  - 362 `rtUrl()`
  - 369 `rtWant()`
  - 370 `rtTick()`
  - 378 `rtRetry(ms)`
  - 379 `rtClose(code, ms)`
  - 380 `rtOpen()`
  - 397 `rtSend(now)`
  - 412 `rtClock(T, p)`
  - 413 `rtRecv(data)`
  - 439 `rtPubIds(pt)`
  - 447 `rtVel(B, i)`
  - 453 `rtPose(id)`
  - 466 `rtTurn(B)`
  - 500 `worldStart()`

## `src/js/ui/10i-shop.js` (585 linjer)

THE SHOP (05.10.2026; supabase/migrations/20261006040000_shop.sql, supabase/functions/shop-checkout and stripe-webhook)

- **1** THE SHOP (05.10.2026; supabase/migrations/20261006040000_shop.sql, supabase/functions/shop-checkout and stripe-webhook)
  - 45 `shopMode()`
  - 51 `realKr(nok)`
  - 53 `shopLabel(nok)`
  - 58 `shopWhat(k, g)`
  - 78 `payBuy(k, give, extra)`
  - 91 `shopPayKind(ua, touch)`
  - 97 `shopPayWay()`
  - 102 `shopFine()`
  - 111 `shopLeaveSave(ms)`
  - 127 `shopGo(k, extra)`
  - 161 `shopYard()`
  - 168 `shopGive(g, srv)`
  - 190 `shopThanks(rc)`
  - 230 `shopBack(list)`
  - 260 `haillProbe()`
  - 268 `haillTell(now)`
  - 274 `haillTell1()`
  - 305 `yardSure(id)`
- **306** HS4: the server is the truth
  - 310 `srvOnly()`
  - 313 `pubAsk()`
  - 320 `achHaillAsk()`
  - 325 `yardUsed()`
  - 335 `srvImport(st)`
  - 348 `shopClaim4()`
  - 367 `srvApply(st)`
  - 457 `shopWords(gifts, thanks, refs)`
  - 467 `shopClaim()`
  - 527 `shopVerify(sid)`
  - 539 `shopStart()`

## `src/js/ui/10ia-romjul.js` (156 linjer)

Romjula 2026 (Jonas 21.12.2026, docs/planer/romjul.md; steg 270): the calendar's window and card, the starter pack's and the

  - 15 `tilbudOk()`
  - 17 `tilbudAsk()`
- **28** the starter pack and the Christmas edition
  - 31 `startOn()`
  - 33 `julPakkeOn()`
  - 38 `tilbudKort(key, pend)`
  - 55 `startVerft()`
  - 61 `startHopp()`
  - 66 `startHoppBind()`
- **67** the calendar
  - 68 `julApnet()`
  - 71 `julVenter()`
  - 73 `julForst()`
- **76** the Christmas flag (steg 271): the account's when JUL.flagg hatches are opened. The server counts and gives it (an entitlement,
  - 84 `julFlaggLinje(ap, d)`
  - 94 `julFlaggSi()`
  - 101 `julApne()`
  - 120 `julKort()`
  - 133 `julVindu()`
  - 150 `tilbudTick()`

## `src/js/ui/10j-paint.js` (297 linjer)

THE PAINT SHOP (Malerverkstedet; Jonas 06.10.2026, docs/engasjement.md): a button of its own under Verft. Your own boat lies

- **1** THE PAINT SHOP (Malerverkstedet; Jonas 06.10.2026, docs/engasjement.md): a button of its own under Verft. Your own boat lies
  - 251 `logoSet(L)`
  - 259 `logoCheck()`
  - 270 `cosSrv(owned)`
  - 276 `giveCos(k)`
  - 292 `regSet(n)`

## `src/js/ui/10q-buymoment.js` (44 linjer)

The moment a boat is bought (M5 in docs/planer/butikker-og-sponsorer.md): the top and the end of the purchase

- **1** The moment a boat is bought (M5 in docs/planer/butikker-og-sponsorer.md): the top and the end of the purchase

## `src/js/ui/10r-sponsor.js` (115 linjer)

Sponsorer in the game (M6, core/09l-sponsor.js): the list from the cloud, the sponsored item card, the link out and the

- **1** Sponsorer in the game (M6, core/09l-sponsor.js): the list from the cloud, the sponsored item card, the link out and the
- **67** the signs' measure, the rules (IAB/MRC Intrinsic In-Game Advertising Measurement Guidelines 2.0, the draft of 14.06.2022;

## `src/js/ui/10s-broker.js` (147 linjer)

Kystmegleren and the cloud (B1–B8 in docs/planer/etter-tonys-test.md, supabase/migrations/20261107140000_broker.sql)

- **1** Kystmegleren and the cloud (B1–B8 in docs/planer/etter-tonys-test.md, supabase/migrations/20261107140000_broker.sql)

## `src/js/ui/10t-kvotemarked.js` (166 linjer)

Kvotemarkedet and the cloud (KM3 of docs/planer/kvotemarkedet.md; the server is KM2, supabase/migrations/20261108230000_kvotemarked.sql)

- **1** Kvotemarkedet and the cloud (KM3 of docs/planer/kvotemarkedet.md; the server is KM2, supabase/migrations/20261108230000_kvotemarked.sql)

## `src/js/ui/10s-mob.js` (202 linjer)

---------- man overboard on the screen (Ø11.6; the core is core/14b-sikkerhet.js) ----------

- **1** man overboard on the screen (Ø11.6; the core is core/14b-sikkerhet.js)
- **55** the actions
- **100** the panel
- **153** the core's word
- **167** the chart plotter (ui/03-map.js renderDyn): the mark, the line to it, the lifebuoy and the person
- **189** the Sikkerhet card in the Redning app (Ø11.7 SK6): the near misses with the day, the place, what each teaches and its source,

## `src/js/ui/10k-friends.js` (135 linjer)

---------- Venner: friends between players (Jonas 09.10.2026; supabase/migrations/20261009180000_friends.sql) ----------

- **1** Venner: friends between players (Jonas 09.10.2026; supabase/migrations/20261009180000_friends.sql)

## `src/js/ui/10x-lag.js` (1485 linjer)

---------- Fiskarlag 2, FL1: the fiskarlag the players found themselves (steg 198; docs/planer/fiskarlag-2.md; Jonas 07.12.2026:

- **1** Fiskarlag 2, FL1: the fiskarlag the players found themselves (steg 198; docs/planer/fiskarlag-2.md; Jonas 07.12.2026:
- **161** the pages
- **249** FL3: the agreements with the fish plants (steg 200; core/09r-lag.js, supabase/migrations/20261207230000_lag2_avtale.sql)
- **361** FL4b A (steg 202): from a cod quota that is full to the lag's agreements on other species
- **412** FL4: the lag's week and the leaderboard of the lags (steg 201; core/09r-lag.js LAG_UKE, supabase/migrations/
- **501** FL5: the lag's records (steg 203; core/09r-lag.js lagRecCap, supabase/migrations/20261208050000_lag2_rec.sql)
- **527** FL5: the league of the lags (steg 203; core/09r-lag.js LAG_LIGA, supabase/migrations/20261208030000_lag2_liga.sql)
- **682** FL2: the lag's channel (steg 199; supabase/migrations/20261208000000_lag2_kanal.sql; Jonas 07.12.2026: «Fritekst på opp til
- **804** FL4b part B (steg 202; docs/planer/fiskarlag-2-kvotesamarbeid.md; 20261208010000_lag2_coop.sql): quota cooperation between
- **948** FL7: «Be laget» (steg 205; core/09r-lag.js LAG_HELP, supabase/migrations/20261208070000_lag2_help.sql; Jonas 08.12.2026:
- **1068** the rest of FL4b: the lag's quotas (steg 209; core/09r-lag.js lagKvRows, supabase/migrations/20261208100000_lag2_kvote.sql;
- **1140** FL8: fadder and recruitment (steg 206; core/09r-lag.js LAG_FAD, supabase/migrations/20261208080000_lag2_fadder.sql; Jonas
- **1375** FL9: Stambordet, the lag's table in every pub (steg 210; docs/planer/fiskarlag-2-samlingssted.md; Jonas 08.12.2026: «et

## `src/js/ui/10y-vhf-audio.js` (295 linjer)

VHF TALK, THE SOUND (steg 207, VHF1; docs/planer/vhf-tale.md V1)

- **1** VHF TALK, THE SOUND (steg 207, VHF1; docs/planer/vhf-tale.md V1)
- **51** IMA ADPCM (plain JS; the fallback every browser can play)
- **81** the frames
- **94** the encoder: Opus where the browser has it both ways, else ADPCM; one per over, so an over still being flushed when the
- **115** the microphone: band-limited to the VHF's band, down to 8 kHz, cut in frames of 60 ms while the button is held
- **184** what is heard: the VHF's sound, built once in a context (also an OfflineAudioContext, for the tests)
- **265** the test panel (#vhfekko only; the players have the radio, ui/10y-vhf.js)

## `src/js/ui/10y-vhf.js` (468 linjer)

VHF TALK, THE RADIO IN THE GAME (steg 209, VHF3; docs/planer/vhf-tale.md V3)

- **1** VHF TALK, THE RADIO IN THE GAME (steg 209, VHF3; docs/planer/vhf-tale.md V3)
  - 45 `vhfOn()`
- **72** the connection
- **166** mute, block and report (V4)
- **244** the button
- **259** why one cannot talk, and the birth year
- **285** what is seen
- **441** once a second: open or close, the position, the channel

## `src/js/ui/10z-kontroll.js` (106 linjer)

THE KEYBOARD AND A CONTROLLER AT THE HELM (S3 of docs/planer/styr-selv.md, 23.12.2026; Jonas: «PC tastatur … ps5 og xbox kontroller»)

- **1** THE KEYBOARD AND A CONTROLLER AT THE HELM (S3 of docs/planer/styr-selv.md, 23.12.2026; Jonas: «PC tastatur … ps5 og xbox kontroller»)
- **30** the keys
- **55** a controller

## `src/js/ui/10zb-egneoyne.js` (66 linjer)

your own eyes on deck (steg 299, FP1, Jonas 26.12.2026; docs/planer/forsteperson.md). The camera button gets a third stop: after

- **1** your own eyes on deck (steg 299, FP1, Jonas 26.12.2026; docs/planer/forsteperson.md). The camera button gets a third stop: after

## `src/js/ui/10l-share.js` (93 linjer)

---------- shared catch marks (Jonas 09.10.2026; supabase/migrations/20261009200000_shared_marks.sql) ----------

- **1** shared catch marks (Jonas 09.10.2026; supabase/migrations/20261009200000_shared_marks.sql)

## `src/js/ui/10m-guestbook.js` (89 linjer)

---------- the guestbooks and Kystfareren (Jonas 09.10.2026; supabase/migrations/20261009220000_guestbook.sql) ----------

- **1** the guestbooks and Kystfareren (Jonas 09.10.2026; supabase/migrations/20261009220000_guestbook.sql)
- **62** Kystfareren: the parts of the coast by where the place lies, south to north, the country's own (ORD.deler, core/01f-land.js)

## `src/js/ui/10n-hail.js` (83 linjer)

---------- tuting and the six phrases at sea (Jonas 09.10.2026; supabase/migrations/20261009240000_hails.sql) ----------

- **1** tuting and the six phrases at sea (Jonas 09.10.2026; supabase/migrations/20261009240000_hails.sql)

## `src/js/ui/10o-ptow.js` (198 linjer)

---------- towing between players (Jonas 09.10.2026; supabase/migrations/20261009260000_tows.sql) ----------

- **1** towing between players (Jonas 09.10.2026; supabase/migrations/20261009260000_tows.sql)
  - 17 `ptowTowing()`
  - 19 `ptowStep()`
- **37** the one who needs help
- **88** the helper
- **136** the polling
- **153** the chart: the asks near, and the card

## `src/js/ui/10p-install.js` (271 linjer)

put the game on the home screen (Jonas 11.10.2026: «Det er viktig at brukerne laster ned spillet»)

- **1** put the game on the home screen (Jonas 11.10.2026: «Det er viktig at brukerne laster ned spillet»)
- **168** a new build is out: «Oppdater nå» (Jonas 06.11.2026: «Varsel ved oppdatering for å kjøre refresh på appen»)
- **209** the test edition's label (L1a, 10.11.2026, docs/planer/lansering-plan.md)
- **241** the browser card on the loading screen (Jonas 03.11.2026, after tilbakemelding #107-#109)

## `src/js/ui/10u-hopp.js` (152 linjer)

---------- Hopp over resten av ruta: the fast-forward button, the card and the purchase (HO2–HO3, steg 105–106; docs/planer/hopp.md) ----------

- **1** Hopp over resten av ruta: the fast-forward button, the card and the purchase (HO2–HO3, steg 105–106; docs/planer/hopp.md)
  - 24 `hopUi()`
  - 29 `hopOpen()`
  - 38 `hopCard(h, q)`
  - 63 `hopHoldTick()`
  - 83 `hopPress(paid, id, min, quiet)`
  - 104 `hopUse(id)`
  - 116 `hopVoid(id, why)`
  - 129 `hopDeliver(id, d)`

## `src/js/ui/10v-profil.js` (119 linjer)

The profile and the founders' badge (Jonas 16.11.2026, before the launch: «profil-side med brukernavn, fartstid, ferdigheter,

- **1** The profile and the founders' badge (Jonas 16.11.2026, before the launch: «profil-side med brukernavn, fartstid, ferdigheter,

## `src/js/ui/10w-fix.js` (169 linjer)

---- an admin's correction, delivered to this game (26.11.2026; supabase/migrations/20261126120000_fixes.sql, the tab «Korrigering» in

- **1** an admin's correction, delivered to this game (26.11.2026; supabase/migrations/20261126120000_fixes.sql, the tab «Korrigering» in
  - 22 `admfixSaved()`
  - 30 `fixBack(f)`
  - 49 `strikeNote(d)`
  - 56 `strikeShow(text, tries, head)`
  - 66 `banCheck(now, startup = false)`
  - 80 `banShow()`
  - 104 `fixBackNow()`
  - 109 `fixClaim()`

## `src/js/ui/11-boot.js` (732 linjer)

---------- boot ----------

- **1** boot
  - 28 `bootStep(next)`
  - 29 `bootAway()`
  - 30 `bootGate(on)`
  - 32 `bootInfo()`
  - 34 `bootDone()`
  - 78 `bootgWrite()`
  - 80 `bootgOk()`
  - 83 `bootgArm()`
  - 92 `bootgNote(s)`
  - 101 `bootgIn()`
  - 108 `bootgOut()`
  - 111 `bootgClear(over)`
  - 113 `bootgReport()`
  - 122 `bootgRescue()`
  - 124 `bootgSafe()`
  - 135 `bootgSay()`
  - 136 `bootMap()`
  - 162 `boot3dAsk()`
  - 167 `boot3dShown()`
  - 181 `boot3dParts(shown, n)`
  - 186 `boot3dSend()`
  - 187 `modelsReady()`
  - 191 `modelsCount(k)`
  - 193 `dataEls()`
  - 194 `dataEarly()`
  - 206 `dataGet(el, opt)`
  - 228 `coastDrop(src)`
  - 230 `coastGet()`
  - 236 `bootData()`
  - 253 `nearTypes()`
  - 260 `dataLate()`
  - 268 `glbWaits(type)`
  - 269 `glbAsk(type)`
  - 271 `glbWant(type)`
  - 283 `ldCover(on)`
  - 288 `ownWait()`
  - 298 `showroomWait(type)`
  - 304 `modelGet(el, near)`
  - 314 `modelIn(t)`
  - 318 `bootDataLate()`
  - 330 `modelsLabel()`
  - 339 `catchWatch()`
  - 340 `catchHold(then)`
  - 341 `catchShow()`
  - 350 `catchText(ms, pct, en)`
  - 355 `catchTick()`
  - 377 `ldBarAt()`
  - 385 `ldBar()`
  - 404 `ldEn()`
  - 418 `ldTip(ld, now)`
  - 435 `bootMapLoad()`
  - 466 `chart0Load()`
  - 467 `bootGame()`
  - 692 `hbLinkOpen()`
  - 705 `bootFail(e)`

## `src/js/ui/11b-watchdog.js` (151 linjer)

THE WATCHDOG (L1d, 10.11.2026, docs/planer/lansering-plan.md; Jonas, valg 16 V4 B: a push when the game is down or hangs)

- **1** THE WATCHDOG (L1d, 10.11.2026, docs/planer/lansering-plan.md; Jonas, valg 16 V4 B: a push when the game is down or hangs)
  - 18 `send(msg, extra)`
  - 44 `wdWhere()`
  - 51 `wdBeat(off)`
- **92** THE BROWSER WITHOUT THE GRAPHICS CARD (25.12.2026, tilbakemelding #1804; Jonas: «Jeg vil bare at brukeropplevelsen skal være så
  - 105 `softApply(gpu)`
  - 121 `softTell()`
  - 131 `softCard()`

## `src/js/figpose.js` (359 linjer)

the people's skeleton (Folk 2, FB6, steg 124): bone matrices from local turns, without WebGL

- **1** the people's skeleton (Folk 2, FB6, steg 124): bone matrices from local turns, without WebGL
  - 17 `figRot(axis, deg)`
  - 22 `figQuat(q)`
  - 27 `figBetween(a, b)`
  - 35 `figSkel(ex, sex)`
  - 44 `figPose(sk, local, root, opt)`
  - 63 `figArms(sk, L, out, fwd, el)`
- **74** from the joints the work asks for to the bones' turns (FB7, steg 125)
  - 86 `figTo(a, b)`
  - 92 `figAxis(R)`
  - 96 `figFrac(R, k)`
  - 98 `figTwist(R, a)`
  - 108 `figIk(S, T, l1, l2, pole)`
  - 118 `figLens(sk)`
  - 134 `figProfile(meshes, sk, C)`
  - 150 `figProfAt(P, y, r, back)`
  - 156 `figProfMax(P, ya, yb, r, back)`
  - 158 `figProfIn(P, a, y, r)`
  - 165 `figHead(o, sk)`
  - 176 `figHandRest(ex, sex, side)`
  - 183 `figGripAt(ex, sex, grip, side)`
  - 191 `figArmOut(S, E, W, Rc, sg)`
  - 210 `figFromJoints(sk, J)`
  - 262 `figStand(sk, seated, hands, S)`
  - 272 `figHandTurn(H0, x, y, z)`
  - 275 `figPoses(sk)`
  - 298 `figGrip(ex, sex, grip, L, side)`
  - 304 `figGripMix(ex, sex, from, to, u, L, side)`
  - 313 `figSkin(p, nor, j, w, M, out)`
  - 331 `figPalette(maxVectors, other)`
  - 335 `figSplit(j, w, maxB, nBones)`
  - 353 `figGL(nb)`

## `src/js/vessel3d.js` (2122 linjer)

- **2** VESSEL MODELS
  - 7 `VB()`
- **60** palette (rgb and gloss)
- **69** the hull: lofted from stations (s = 0 at the transom or stern post, 1 at the stem)
  - 75 `hullShape(H)`
  - 120 `hullBuild(o, hs, lod)`
  - 153 `hullCap(hs)`
- **160** fittings
  - 162 `wallWin(o, gb, A0, B0, A1, B1, sill, top, nwin, wallC, frameC, mull)`
  - 174 `partHouse(o, gb, p, y0, hs)`
  - 196 `partMast(o, p, base)`
  - 205 `partExhaust(o, p, base)`
  - 207 `partRails(o, hs, p)`
  - 212 `partGallows(o, hs, p)`
  - 216 `partHauler(o, hs, p)`
  - 221 `partDavit(o, hs, p)`
  - 226 `partTubs(o, hs, p)`
  - 235 `partPots(o, hs, p)`
  - 238 `partRaft(o, p, base)`
  - 239 `partFenders(o, hs, p)`
  - 241 `partEngineBox(o, hs, p)`
  - 242 `partThwart(o, hs, p)`
  - 244 `partTiller(o, hs, p)`
  - 245 `partJukse(o, hs, p)`
  - 247 `partPort(o, hs, p)`
  - 249 `partDrum(o, hs, p)`
  - 252 `partShelter(o, hs, p)`
  - 257 `partBlock(o, gb, p, y0, hs)`
  - 262 `partFunnel(o, p, base)`
  - 263 `partGantry(o, hs, p)`
  - 266 `partRamp(o, hs, p)`
  - 267 `partDoors(o, hs, p)`
  - 268 `partCrane(o, hs, p)`
  - 269 `partBlockP(o, hs, p)`
  - 270 `partNetBin(o, hs, p)`
- **272** one spec per type: the hull and the fittings. The skiff is hand-built in view3d.js
- **391** detailed models from GLB files (tools/boats, built in Blender from the yards' drawings)
  - 407 `glbParse(b64)`
  - 486 `glbLoad(type)`
  - 493 `glbPart(type, name)`
  - 495 `glbPeek(G, name)`
  - 499 `f32cat(...A)`
  - 502 `f32moved(p0, ...M)`
  - 509 `brimPaint(type, liv)`
  - 512 `glbPaint(part, liv, type)`
  - 520 `glbZones(type)`
  - 527 `glbModel(type, lod, liv)`
- **553** the places a model does not carry in its own anchors (kit), added to them when it is read (glbModel): the ladder aft and the line
- **558** the ladder aft (FOR-2013-11-22-1404 § 63, read on Lovdata 06.11.2026: «På fartøyets aktre del skal det være montert fast leider med
- **574** the place over the stern for the line setter or the net chute (OPP5, 10.11.2026; tools/deck/oppgr.py): [x, y, z, ry, mag], the
  - 592 `vesselSpec(type)`
  - 593 `buildVesselModel(type, lod, liv)`
  - 634 `vesselGeo(type, hs, sp, house, anch)`
  - 650 `vesselModel(type)`
  - 651 `geoOf(type)`
- **658** the paint shop (ui/10j-paint.js; Jonas 06.10.2026): the hull colours a player can paint their own boat in, in VC's scale. A boat's
  - 680 `modelLiv(L)`
  - 689 `hullLiv(b)`
  - 690 `livKey(liv)`
  - 692 `livGeo(liv)`
  - 699 `livStr(b)`
  - 719 `livPen(s)`
  - 721 `livMark(s)`
  - 726 `livPaint(s)`
  - 733 `livFlag(s)`
  - 734 `livParse(s, type)`
- **740** paint designs (Malerverkstedet): a stripe under the sheer (ripe), a second colour on the lower topsides (totone), a stripe at the
  - 744 `topsides(type)`
  - 780 `designLines(TS, liv)`
  - 792 `glbDesign(type, part, liv)`
  - 825 `designFits(type, k)`
  - 832 `kitLiv(liv)`
- **834** flags (Malerverkstedet, 07.10.2026): the ensign at the stern as a picture, so any nation and shape can fly. Each flag is drawn here
- **924** the company logo (Malerverkstedet, 07.10.2026): made here from a sign, initials and two colours, or the player's own picture
  - 935 `logoCanvas(cv, L, img)`
  - 951 `logoStrips(type)`
  - 979 `stripBare(type, st)`
  - 994 `logoStr(L)`
  - 995 `logoParse(s)`
  - 999 `flagCanvas(cv, code, shape, logo)`
  - 1011 `flagOf(L)`
- **1014** the boat's name on her hull (Jonas 07.10.2026: «Pass på at båtnavnet vises godt på skroget på alle båtene»): a strip on each side
  - 1023 `hullTris(type)`
  - 1040 `sideStrip(type, frac, hMax, aspect, drop, band)`
  - 1085 `nameStrips(type)`
  - 1121 `stripProud(type, st)`
  - 1144 `stripPaint(type, st)`
  - 1182 `markStrips(type)`
  - 1195 `stripSearch(type, lh, first0, fr, PAINT, avoid)`
  - 1220 `callStrips(type)`
  - 1233 `paintUnder(type, B, T, pt, liv)`
  - 1249 `inkEdge(under, ink)`
  - 1252 `callRGB(type, liv)`
  - 1255 `anchorLen(bw)`
  - 1262 `anchorFluke(L)`
  - 1264 `anchorSeat(P, bw)`
  - 1279 `markRGB(type, liv)`
  - 1283 `hullRGB(type, liv)`
- **1293** where the name is painted (Jonas 04.11.2026: «Det som er mest vanlig er at navnet på båten skrives i blokkbokstaver på kanten av
  - 1305 `stripOut(B, T)`
  - 1308 `facingTris(P, dir, keep)`
  - 1323 `rayZ(T, x, y, dir, za, zb)`
  - 1334 `crossStrip(T, xa, xb, y0, y1, z0, zw, dir, off)`
  - 1345 `clearStrip(T, B, Tp, z0, zw, dir)`
  - 1352 `crossPaint(T, xa, xb, y0, y1, dir, za, zb)`
  - 1363 `halfWidth(T, y, z0, zw, dir, wmax)`
  - 1374 `houseFront(type, P, Gl, V)`
  - 1417 `transom(type, P, V)`
  - 1463 `namePlaces(type)`
  - 1489 `placeRGB(type, p, liv)`
  - 1491 `nameInkLight(rgb)`
- **1495** the name's lettering (TP2, steg 109; Jonas 12.11.2026, V4 B: «Tre skrifter og farge»): three letterings real boats carry, block
  - 1504 `contrastOf(a, b)`
  - 1507 `nameStyle(L)`
  - 1509 `livName(s)`
  - 1510 `livHome(s)`
  - 1512 `nameInk(under, c)`
  - 1516 `npcKit(L, B)`
  - 1522 `npcModelKey(type, lod, liv)`
  - 1525 `npcModel(type, lod, liv)`
  - 1529 `npcModelDrop(k)`
- **1530** the people: one skinned figure per look, from src/data/folk2.b64 (Folk 2, steg 124 and 125; the page's glb-worker)
- **1536** the kits
  - 1554 `vestKit(K)`
  - 1566 `figSkelOf(sex)`
  - 1572 `figPart(name, kit, sex)`
  - 1588 `figParts(kit, opt)`
  - 1601 `figMesh(kit, opt)`
  - 1615 `figProfOf(sex, torso, vest)`
  - 1620 `figHeadOf(sex)`
  - 1629 `figBake(B, x, y, z, seated, hands, kit)`
  - 1638 `figDraws(M, maxB)`
  - 1647 `figPal(M, bones)`
  - 1651 `figWeld(M)`
  - 1661 `vesselSVG(type, w, h)`
- **1699** the deck map: where people can walk on each type (the crew plan, docs/mannskap-plan.md)
  - 1708 `deckMap(type)`
  - 1871 `tillerSit(K, grip)`
  - 1873 `potSpots(type, h = 5, max = 12)`
  - 1923 `potRail(type, at)`
  - 1935 `deckPass(M, k, q)`
  - 1940 `passLine(M, A, B)`
  - 1942 `linkPass(M, k, q)`
  - 1946 `deckComp(M)`
  - 1956 `deckPath(M, a, b, busy)`
- **1988** the lanterns after Sjøveisreglene (FOR-1975-12-01-5, rules 22–30, read on Lovdata 17.10.2026; docs/batplan.md del 11)
  - 2001 `lanterns(G, V, st)`
  - 2044 `deckPoints(type)`
  - 2121 `vesselFresh(type)`

## `src/js/deckcrew.js` (2223 linjer)

- **2** CREW3D: the people aboard as agents who walk the deck (docs/mannskap-plan.md, del 1; Jonas 17.10.2026: no teleporting)
  - 14 `crewSim(src)`
- **51** the kit on the deck, out of the walking map
- **130** the nets aboard in their tubs (F8, OB3): NET_TUB nets to a 460 l tub (assumed; a 27.5 m net is some 35-40 l in a heap), the
- **161** setting the line and the nets (F4, F20, OB3; Jonas 09.11.2026: «at arbeidet ombord utføres på en så ekte måte som mulig»): the
- **235** the line tubs, each by itself (steg 125f; STAMPER, Jonas 15.11.2026: «tomme linebøtter stables i hverandre etter hvert som
- **414** the landing, the ice and the freight at the quay (OB4, 11.11.2026; docs/planer/om-bord.md F10, F11, F22, F23; Jonas 09.11.2026:
- **498** the deck washed down, the packed lunch and the cold (OB14, 11.11.2026, docs/planer/om-bord.md F12-F14; the roles 'spyl',
- **520** the wooden stools (steg 125f; Jonas 15.11.2026: «en trekrakk i stedet for de hvite kassene når de egner eller har pause», and for
- **571** where the work is on this deck: [x, z, heading, task] in the boat's frame (the heading as the view draws it: 0 forward, +pi/2 to starboard)
- **685** what the game says: everyone's station this minute, and the boat's state
- **708** the lines and the fenders round a quay (OB2, Jonas 09.11.2026; docs/planer/om-bord.md F1-F3)
- **826** a free person: something to do for a while, by the weather, the hour and their nature
- **832** no limb through a wall, the rail or anything else (Jonas 23.10.2026: «Sørg også for at mannskapet aldri "clipper" gjennom vegger,
- **961** the work at its place, clear of everything: at the rail the hands go to the rail's own top (a step back when it is close), at the
- **985** a cell of one's own: the goals already given are taken, and a new one at least SEP from them (the nearest free cell within a metre)
- **998** the agents follow the people aboard
- **1142** the body on its way, clear of everything: the shoulders and the chest and back as upright lines; one that would go through a wall
- **1157** nobody walks through anybody (FB8, 25.12.2026): he who walks sees the one in his way a metre ahead and goes round him, off his own
- **1244** no way over the deck between two parts of it (fore and aft of the house on the big boats): through the house, out of sight for
- **1254** the sea legs' room where someone stands (FB4; seaLegs' room, rail and stepOk). Someone upright in the world on a deck that
  - 1421 `sternKit(vt)`
  - 1423 `moorSpots(G, sd)`
  - 1431 `npcCrewCtx(n, G)`
- **1437** the sea legs (FB4, steg 120, 13.11.2026; docs/planer/folk-2.md; Jonas: «at mannskapet oppfører seg som ekte mennesker»): someone
  - 1470 `seaState()`
  - 1474 `seaKnee(dref, dnow)`
- **1475** the feet walking (FB3, steg 121, 16.11.2026; docs/planer/folk-2.md FB3; Jonas 16.11.2026: «Start FB3 i en ny økt»): a foot on
  - 1512 `footState()`
  - 1515 `footSpots(s)`
  - 1517 `footLen(v, reach)`
  - 1532 `footStep(s, inp)`
  - 1539 `footStep1(s, inp)`
- **1595** the limbs (FB2, steg 123, 13.11.2026; docs/planer/folk-2.md; Jonas: «Kjør på med FB2 i en ny økt»): the upper arm, the forearm,
  - 1932 `limbLen(c)`
  - 1944 `ik2(Rt, Tg, L1, L2, pole, o)`
  - 1955 `torsoPt(q, b, tw)`
  - 1957 `torsoInv(q, b, tw)`
  - 1964 `reachBody(sh, tg, reach, b0, o)`
  - 1980 `armIk(s, tg, sd, L, o)`
  - 2025 `armHand(s, hd, sd, L, o)`
  - 2031 `legDrop(hips, feet, L, most)`
- **2034** from one pose to the next, the eyes on the work, the breath and the weight (FB8, first part, 25.12.2026; Jonas: «Se på
  - 2076 `livChan(n)`
  - 2079 `livState(seed)`
  - 2082 `livTame(c, w)`
  - 2086 `livEase(c, x, dt, w, kn)`
  - 2103 `livTurn(c, M, dt, w)`
  - 2116 `livPlace(m, x, z, now)`
  - 2123 `livElbow(q, E, S, W, dt, w)`
  - 2130 `livBack(m, to, dt, on)`
  - 2133 `livSpring(s, to, dt, w, z)`
  - 2139 `livWeight(T, seed)`
  - 2142 `livBreath(T, seed)`
  - 2144 `livGlance(T, seed, work)`
  - 2166 `seaLegs(s, inp)`

## `src/js/view3d/00-head.js` (241 linjer)

- **2** 3D VIEW (plain WebGL, no dependencies)
  - 62 `pxTick(dt, fps, now)`
  - 75 `midTick(dt, fps, now)`
  - 82 `qualSet()`
  - 109 `aqSave()`
  - 112 `aqStrike(k, l)`
  - 114 `aqTell(lvl)`
  - 122 `aqTop()`
  - 124 `qmDown(why)`
  - 133 `qmAlive(on)`
  - 138 `qmCrashCheck()`
  - 146 `qmFrame(rdt, now)`
  - 152 `qualTick(dt, fps, now)`
  - 179 `aqTrial(dt, fps, now)`
- **213** math
  - 214 `persp(fovy, asp, n, f)`
  - 215 `viewDir(f, up)`
  - 222 `mul(a, b)`
  - 223 `model(px, py, pz, yaw, pitch, roll)`
- **231** noise
  - 232 `vn2(x, y, s)`
  - 236 `vnh(a, b, s)`
  - 237 `fbm(x, y, o, s)`
  - 238 `ridged(x, y)`
  - 239 `rng(seed)`

## `src/js/view3d/01-shaders.js` (1122 linjer)

---------- shaders ----------

- **1** shaders
- **193** the sea by the shore (Fysikk 4, F4, 09.11.2026)
- **366** the foam map (Fysikk 4, F1): the foam the boat and the sea leave in the water
- **482** the boat's own foam, when she has way on
- **500** the eddies a slow hull sheds by her trailing side (the keel sliding, the screw's wash), laid there and left lying as she
- **505** where a slam and the spray land (F3b): four patches, fixed names
- **507** the whitecaps, as the sea shader finds them (WCAPS, F3): where the waves break, the compression of the surface over the
  - 1008 `cloudStep(dt)`
  - 1015 `skyFrame(u, Hh, tn, bv)`
  - 1033 `glsl3(src, fs)`
  - 1046 `progStart(vs, fs, attrs, nm = '?')`
  - 1056 `progEnd(P, again)`
  - 1066 `program(vs, fs, attrs, nm = '?')`
  - 1068 `progWait(list)`
  - 1074 `programA(vs, fs, attrs, nm)`
  - 1075 `buf(data, target, usage)`
  - 1080 `airSet(u, terr)`
  - 1097 `sunT0()`
  - 1104 `attr(loc, b, size)`
  - 1120 `upload(pos, col, idx)`

## `src/js/view3d/02-mesh-terrain.js` (132 linjer)

---------- mesh builder ----------

- **1** mesh builder
  - 2 `MB()`
- **52** terrain
  - 97 `sjoBed(x, z, h, sd)`
  - 105 `terrRaw(x, z, dil)`

## `src/js/view3d/03-berths-naust.js` (466 linjer)

---------- The water at the berths the company holds in the coast's harbours (core/07e-havn.js) ----------

- **1** The water at the berths the company holds in the coast's harbours (core/07e-havn.js)
  - 8 `berthPits()`
  - 34 `npcPits()`
  - 54 `berthPit(x, z, h)`
- **69** Father's naust and the Finnsnes shop (tools/harbour/naust.py, butikker.py n; where: core/07c-naust.js)
  - 86 `rorbuNow()`
  - 92 `sitesNow()`
  - 136 `siteLift(F, o, u, nn, max = 2.5)`
  - 146 `siteTerr(x, z, h)`
  - 174 `onSite(x, z)`
  - 184 `tileIn(kind, tx, ty)`
  - 185 `tileH(L, kind, x, z)`
  - 192 `terrH(x, z)`
  - 203 `unitTerr(x, z, h0)`
  - 236 `terrCoarse(x, z, dil)`
  - 246 `forestAt(x, z)`
  - 258 `forestCell(one, LF, ct, c, r)`
  - 265 `coverAt(x, z, cv, ck, k)`
  - 293 `satRead(L, x, z)`
  - 305 `satAt(x, z, cv, o)`
  - 313 `covBlk(LC, bx, by)`
  - 317 `coverRing(LC, ix, iz)`
  - 327 `coverClass(x, z)`
  - 345 `runAll(g)`
  - 347 `sliceRun(J, end)`
  - 348 `meshBegin(x0, z0, sx, sz, n, hf)`
  - 352 `meshRows(B, until)`
  - 370 `gridIdx(n)`
  - 393 `meshEnd(B)`
  - 394 `makeMesh(x0, z0, sx, sz, n, hf)`
  - 395 `freeMesh(m)`
  - 397 `nearSurf(M, x, z)`
  - 407 `unitPatch(U, M)`
  - 432 `buildPatches()`
  - 441 `buildTerrain()`
  - 450 `stream3d()`

## `src/js/view3d/04-vec-packs.js` (427 linjer)

---------- the coast's packs (01c-vec.js, part 4 of the coast-wide plan): buildings, roads, bridges, piers and breakwaters ----------

- **1** the coast's packs (01c-vec.js, part 4 of the coast-wide plan): buildings, roads, bridges, piers and breakwaters
  - 8 `tileStatics()`
  - 39 `tileStep()`
  - 59 `drawTileStatics(TM, eye)`
  - 70 `meshTask(kind, cur, x0, z0, span, n, hf, done)`
  - 89 `meshStep()`
  - 107 `recolorAll(sn)`
  - 108 `recolorStep()`
  - 113 `staleMesh(kind)`
  - 114 `staleOver(pk)`
  - 126 `updateFar()`
  - 137 `meshH(m, x, z)`
  - 142 `shadeH(x, z, dd)`
  - 144 `shSeed(m, old)`
  - 153 `updateShadows()`
  - 192 `sunGridStep(key, d)`
  - 225 `sgUpload(J)`
  - 233 `updateMid()`
  - 245 `finStream()`
  - 267 `dtmStream()`
  - 283 `updateNear()`
  - 287 `nearWanted()`
  - 297 `fineWanted()`
  - 319 `recolor(m, snow)`
- **415** the breakwaters' armour stones: a mesh a breakwater, drawn only within STONE_R of the eye (beyond it a stone is less than a
  - 419 `stonesOf(list, build)`
  - 424 `drawStones(list, TM, eye)`

## `src/js/view3d/05-quays-breakwaters.js` (435 linjer)

---------- villages and quays ----------

- **1** villages and quays
  - 10 `fyrInto(m, f)`
  - 32 `coneInto(m, x, y, z, r, h, k)`
  - 38 `ballInto(m, x, y, z, r, k)`
  - 43 `prismInto(m, x, y0, z, r, y1, n, k)`
  - 51 `arrowInto(m, x, y, z, deg, k)`
  - 61 `figInto(m, x, y, z, square, k)`
  - 74 `cairnFoot(m, x, z, base)`
  - 76 `bandsInto(m, x, y0, z, w, y1, ks)`
  - 79 `topInto(m, x, y, z, s, kind)`
  - 93 `markInto(m, mk, tag, solid = true)`
  - 132 `marksStatics()`
  - 143 `buildStatics()`
  - 181 `pierInto(m, q, tag)`
  - 202 `pierPiles(m, q)`
  - 210 `fitAdd(tag, f)`
  - 211 `fitDrop(tag)`
  - 212 `drawFits(eye, VP)`
  - 224 `seaOff(cx, cz, nx, nz, L, ax, az)`
  - 227 `quayFit(m, x, z, ax, az, nx, nz, L)`
  - 242 `slabInto(m, pts, tag, cut)`
  - 261 `bridgeInto(m, br, tag)`
- **302** breakwaters (the user's wish 03.10.2026: they shelter the boats at the quays, and should look it)
  - 310 `rockInto(m, x, y, z, sx, sy, sz, seed, k)`
  - 325 `moundTop(x, z)`
  - 334 `moundInto(m, pts, seed, unit, tag, sm)`
- **398** harbour fittings along the berth faces: tyres hung on chains, a timber fender beam, the yellow edge and bollards
  - 400 `obox(nb, c, u, n, len, wid, y0, h, k)`
  - 410 `bollardsAt(f)`
  - 411 `buildHarbourFittings()`

## `src/js/view3d/06-buildings-lights.js` (458 linjer)

---------- real buildings (OpenStreetMap), streamed in 1 km chunks inside the terrain corridor ----------

- **1** real buildings (OpenStreetMap), streamed in 1 km chunks inside the terrain corridor
  - 6 `bldCells(key)`
  - 14 `vecBldIn(t, key)`
  - 18 `loadBuildings()`
  - 43 `onQuayStrip(x, z)`
  - 52 `bldNear(x, z, r)`
  - 59 `bldOnUnit(B, i)`
  - 71 `buildChunk(key, detail)`
- **115** details: chimney, windows, doors (only close to the boat)
  - 165 `addTrees(m, key, srcs, snowy, c)`
  - 201 `addRoads(m, key, snowy)`
  - 224 `julaStar(G, x, y, z, ux, uz, R)`
  - 229 `julaString(G, x, z, l, w, y, rh, ca, sa, multi)`
  - 237 `julaKirke()`
  - 238 `freeChunk(c)`
  - 239 `updateChunks(maxBuilds)`
  - 260 `drawBuildings(TM, eye, R)`
  - 287 `lightBridgeY(o)`
  - 290 `lightY(L, x, z)`
  - 294 `lightOn(L, t)`
  - 295 `drawSeaLights(VP, eye, t, near)`
- **310** lights that light up round them at night (the user's wish 03.10.2026)
  - 315 `pickLights(eye, t)`
  - 341 `plSet(u)`
  - 346 `drawBeams(VP, eye, t)`
  - 397 `workLights(type, G)`
  - 414 `airGlow()`
  - 415 `drawWorkCones(VP, eye, t, BMrel, VG)`
  - 451 `drawChunkLights(VP, eye)`

## `src/js/view3d/07-harbour-unit.js` (373 linjer)

---------- the harbour unit (tools/harbour/kaimottak.py): quay, fish plant, crane, forklift, ice silo and bunker station in one ----------

- **1** the harbour unit (tools/harbour/kaimottak.py): quay, fish plant, crane, forklift, ice silo and bunker station in one
  - 16 `unitModel(v)`
  - 27 `byggNear(M)`
  - 42 `unitBody(U)`
  - 50 `unitWing(U, near)`
  - 58 `onUnit(x, z, m)`
  - 62 `craneGeo(P, q)`
  - 70 `drawUnitParts(P, eye, q, st, k, ch, T)`
- **88** the yard's ship lift (tools/harbour/verft.py y; Jonas 07.10.2026: «dock eller slipvogn som kan tørrlegge alle båtene»)
  - 106 `slipPose(U, A, k, c0, h0, Lb, Bb, kf)`
  - 118 `liftStep(dt, b)`
  - 139 `drawYardLift(U, eye, M, UM)`
  - 145 `drawYardCables(U, M, UM)`
  - 152 `drawVogn(U, M, UM)`
  - 158 `drawLiner(U, M, UM)`
  - 175 `drawUnits(eye, VP, near, far, skip, past)`
  - 195 `siteSnow(P, snow)`
  - 209 `siteModel(k)`
  - 219 `drawSites(eye, VP, near, far, past)`
- **230** sponsors' signs (M7, docs/planer/butikker-og-sponsorer.md F2 and 4.4)
  - 260 `signFlag(t)`
  - 275 `signTex(sp)`
  - 289 `signSeen(M, F, VP, eye)`
  - 301 `drawSigns(eye, VP)`
  - 339 `signOcc(VP)`
  - 358 `signUi(ok, M, F, VP, now)`
  - 372 `signTake()`

## `src/js/view3d/07b-byggflater.js` (141 linjer)

---------- the buildings' surfaces (steg 320, docs/planer/bygg-2.md B0) ----------

- **1** the buildings' surfaces (steg 320, docs/planer/bygg-2.md B0)
  - 43 `upB(L)`
  - 66 `freeB(m)`
  - 70 `flateOn(VP, near)`
  - 79 `flateFrame(rdt)`
  - 88 `flateOff()`
  - 89 `drawB(m, M)`
  - 96 `flateAsk()`
  - 112 `flateTex(bm)`

## `src/js/view3d/08-plants.js` (923 linjer)

---------- fish plants: the harbour unit's crane, forklift, door and chute at work, and the people on the quay ----------

- **1** fish plants: the harbour unit's crane, forklift, door and chute at work, and the people on the quay
  - 3 `plantLayout(pt)`
  - 13 `buildPlants()`
  - 23 `buildPlantParts()`
  - 58 `roundAt(R, T)`
  - 69 `plantRounds(P)`
  - 96 `workLow(st, T, idx)`
  - 134 `shovelPath(st, eye, T, idx, y)`
  - 158 `workTurn(st, eye, T, idx)`
  - 177 `drawShovel(G, B, tip, full, c, box, top)`
- **188** the cold on the people on deck (OB14, F14): when the cold and the wet cost (13-work.js idleEnv().cold over CHILL), the hood of
  - 193 `deckChill()`
  - 194 `hoodOf(col)`
  - 205 `coldLook(l, hood)`
- **206** the sea legs in the drawing (FB4, steg 120; deckcrew.js seaLegs and SJOBEIN): for someone on a deck at sea (st.sea: whose
  - 214 `seaSet(sim, a, M)`
  - 217 `deckN(M)`
  - 218 `seaNow(st, h, y)`
  - 229 `bootM(foot, h, n)`
  - 234 `leanM(h, lr, lf)`
  - 243 `footNow(st, LL)`
- **248** from pose to pose, the eyes, the breath and the weight (FB8; deckcrew.js LIV, livEase): whose state (st.mv, kept with the
  - 250 `livNow(st, T, eye)`
  - 257 `livSea(m, o, k, sit)`
  - 262 `drawWorker(P, st, eye, T, idx)`
  - 267 `drawWorker0(P, st, eye, T, idx)`
- **415** the work on deck, step by step (Jonas 20.10.2026: «Alle deler av arbeidsprosessene må ha egne animasjoner»); the places the
- **530** the breaks (Jonas 23.10.2026: «Husk at vi må ha animasjoner for alle handlinger og aktiviteter»; core/13-work.js idleAssign)
- **587** the legs, the torso, the head and the arms (FB2, steg 123; deckcrew.js LEMMER, ik2, armIk, reachBody, legDrop): the hands
- **646** what he holds close is put clear of his own trunk before the hands are solved, and the hands are where the thing has its
- **750** his eyes on what his hands do (FB8): the head turned and bent most of the way to it, the eyes the rest. Idle he looks at one
- **782** the figure (FB7): the joints above in his own frame (x to his right, y up, z back, from where he stands), turned into
- **855** the props of the deck work (the poses above): the fish in the hands and on the table, the guts over the rail, the crate and the

## `src/js/view3d/09-landing-deck.js` (1107 linjer)

---------- landing the catch ----------

- **1** landing the catch
  - 23 `deckSlots(kind)`
  - 39 `fkRun(P, back, Q)`
  - 58 `legAt(g, w)`
  - 67 `landLoad(L, j)`
  - 85 `drawLiveTub(KL, M, K, j)`
  - 91 `hatchSide(G, Hh)`
  - 92 `hatchFishOpen()`
  - 93 `hatchOpenK()`
  - 96 `landOff(L)`
  - 100 `landBack(L)`
  - 111 `shipQuay(P, BMrel, eye, VG)`
  - 117 `shipAim(C, x, z, hook)`
  - 119 `shipPark(C)`
  - 123 `landScene(P, T, BMrel, eye)`
  - 243 `follow(P, key, st, T, v)`
  - 251 `drawPlant(P, eye, VP, T, BMrel)`
  - 324 `plantsCoast(eye)`
  - 332 `nearestPlant(eye)`
- **334** work on deck: the bleeding tub and the gutting table on the after deck; whoever works the deck guts or ices there
  - 336 `deckActivity()`
- **345** the deck kit (the user's wish 19.10.2026, tools/deck/*.py): the fish tubs, the gaff and the knife, the gutting table and
  - 349 `kit(f, nm)`
  - 352 `kitX(f)`
  - 367 `handOver(FG, what)`
  - 385 `handFrame(z0, sp, side)`
- **392** nothing through a person (Jonas 13.11.2026: «Sørg for at objekter ikke kan clippe inn i menneskene»; the tests' measure of
  - 400 `thingPts(m)`
  - 407 `thingName(m)`
  - 410 `thingBox()`
  - 412 `thingClip(tol)`
  - 433 `handSpecs(st, F, R, hands)`
  - 479 `toolM(A, dir)`
  - 489 `dkFv()`
  - 505 `flapK(T, w)`
  - 507 `flap(T, w, k, sp, kg)`
  - 511 `tug(T, w, m)`
  - 513 `fishSplash(E, kg, n)`
  - 521 `fishSurf(id, y, E, kg, T, w)`
  - 530 `dkEvent(kind, at, sp, kg, o)`
  - 537 `dkFor(who, p, task)`
  - 548 `dkEv(e, BMrel, G)`
  - 550 `catchQ()`
  - 557 `dkTick()`
  - 581 `dkWet(bp, hr)`
  - 585 `dkWetDraw(VP)`
  - 590 `dkBloodDraw(VP)`
  - 606 `rigAt(G, kind, d)`
  - 611 `drawNetTub(BMrel, at, fill, ry)`
  - 619 `drawLineTubs(BMrel, at, n, baited, green, ry, fill)`
  - 630 `drawTub1(M, f, green, top, coil)`
  - 637 `magTubs(BMrel, G)`
  - 640 `magPts(G)`
- **642** the line tubs where the deck crew's account has them (steg 125f, deckcrew.js STAMPER and lineTubs): every tub by itself, in
  - 646 `drawStamper(BMrel, G, LT, fill)`
  - 654 `stamperNow(G)`
  - 657 `drawTubList(BMrel, G, d, F, at)`
  - 666 `drawLineOp(BMrel, G, d, g)`
- **676** the nets aboard (F8, OB3): NET_TUB to a tub, the tubs where the deck has room for them (deckcrew.js netTubs), the first ones
  - 679 `netsAboard(g)`
  - 681 `netTubsNow(G, d, n)`
  - 685 `netFrom(G, d, g)`
  - 686 `drawNets(BMrel, G, d, n)`
  - 688 `drawNetsOp(BMrel, G, d, g)`
  - 692 `jobTubs(j)`
  - 696 `drawMendNet(BMrel, G, d, R)`
  - 710 `drawRigRest(BMrel, G, d)`
- **730** the kit on the model's places (G.kit, from the boat's model; tools/deck): the life-saving gear the rules ask for (V.lsa,
  - 736 `boyeCanvas(txt)`
  - 742 `boyeTex()`
  - 749 `ladderMesh(L)`
  - 757 `boyeQ()`
  - 760 `drawSafety(BMrel, G, VP, t, nt)`
  - 802 `cargoUnits(G)`
  - 803 `drawCargo(BMrel, G, hide)`
  - 818 `crFrames(X, Q, BMrel, p)`
  - 827 `crLink(X, a2)`
  - 830 `drawCrane(BMrel, G, VP, t, d)`
- **891** the fish tubs on an open boat's deck (core/07f-kar.js, docs/planer/fiskekar-dekk.md, Jonas 04.11.2026)
  - 902 `karPlan(key, spec, kg, dims)`
  - 911 `karSpec()`
  - 912 `karShown()`
  - 914 `drawKarLoad(M, load, key, washed)`
  - 934 `karPlaces(vt)`
  - 938 `drawCatchTubs(BMrel, vt, skip, washed)`
  - 944 `karTop(vt, i)`
  - 947 `karFilling(vt)`
- **948** the ice box (tools/deck/fisk.py iskasse, the 300 l tub in blue): it stands on deck at its place (the model's kit.iskasse, under
  - 951 `iceBoxAt(vt)`
  - 957 `iceBoxTop(vt)`
  - 962 `drawIceBox(BMrel, vt, shovelIn)`
  - 973 `shaftM(A, B)`
- **977** the sling (tools/deck/fisk.py slynge_*): the master link on the crane's hook at H (eye-relative, its top), a strap from the ring
  - 979 `drawSling(H, M, swing, k)`
- **997** the bleeding tub (Jonas 04.11.2026: «se at blodet og fisken fyller karet på en ordentlig måte»): the 300 l tub at the model's
  - 1001 `drawBleedTub(BMrel, W, d, ux, uz, KT, KW)`
  - 1028 `drawLiveWell(M0, D)`
  - 1039 `dkTub(G)`
  - 1040 `drawDeck(BMrel, eye, VP, t, DK)`

## `src/js/view3d/10-gear.js` (881 linjer)

---------- passive gear: buoys at both ends of every set, and the work over the rail when setting and hauling ----------

- **1** passive gear: buoys at both ends of every set, and the work over the rail when setting and hauling
  - 3 `buildGear()`
- **49** the autoline's marks over the stern (H2d2, 06.11.2026)
  - 54 `aMarks(a, b, n, zc)`
  - 67 `aMarksOf(s, zc, key)`
  - 73 `autoMarks(BMrel, eye, t)`
  - 94 `aLive(M, m, t)`
  - 95 `aMarksPush(L, M, filt)`
  - 97 `drawGearSea(eye, t, VP, H)`
  - 134 `drawAutoDrops(eye, t)`
  - 164 `underProf(s, kind)`
  - 182 `drawGearUnder(VP, eye)`
  - 243 `drawSetting(BMrel, t, g, G, stack, x0, over)`
  - 289 `drawAutoSet(BMrel, t, g, G)`
  - 303 `haulFish(g)`
  - 313 `haulModel(kind)`
  - 323 `gopHauls()`
  - 337 `potDeck(G, HP, sx, d, pw, vt, ph)`
  - 348 `potSet()`
  - 353 `potPlaces(G, d, HP, sx, PS)`
  - 361 `drawPotStacks(BMrel, K, n, PS)`
  - 370 `stackTop(K, i, d, PS)`
  - 374 `potsAboard()`
  - 375 `drawPotsAboard(BMrel, G, d, n)`
  - 387 `tankAt(x, z, d, vt)`
  - 406 `potU(g, t)`
- **413** the wrasse pots (leppefiskteiner, 23.12.2026)
  - 419 `lepStack(k)`
  - 425 `lepSlot(i)`
  - 426 `drawLepStacks(BMrel, n)`
  - 435 `lepWork(BMrel, t, g, s, G, HP, sx, d, skiff, seg)`
  - 485 `drawPots(BMrel, t, g, G, HP, sx, d, skiff, seg)`
  - 544 `drawCrabTank(BMrel, G, d, sx, HP)`
  - 553 `autoPort(G)`
  - 558 `aCleanS(HM, L)`
  - 560 `drawAutoSlides(BMrel)`
  - 567 `drawHaulRest(BMrel, G, d, VP)`
- **590** the upgrades one can see on deck (OPP5 of docs/planer/oppgraderinger.md, 10.11.2026; tools/deck/oppgr.py)
  - 595 `sternPick()`
  - 598 `magLegs(vt, G, P, X)`
  - 600 `drawStern(BMrel, G, VP)`
  - 612 `gaffRail(vt, G)`
  - 632 `drawGaffRest(BMrel, G, VP)`
  - 641 `drawUpg(BMrel, G, d, VP)`
  - 644 `snoHauler(BMrel, G, VP, a)`
- **646** the snow crab vessel's work (H3d2, 08.11.2026; her places are the model's, tools/boats/krabbe50.py anchors.snok and kit.pots,
  - 661 `snoCrabs(BMrel, p, n, pr)`
  - 663 `snoWork(BMrel, t, u, g, s, G, d, base, KP, XP, seg, PS)`
  - 758 `snoSort(BMrel, u, s, g, TS, TB, TW, TL, hole, dch, dOut, TUB, ST, k0…)`
  - 774 `drawGearOp(BMrel, eye, VP, t)`

## `src/js/view3d/11-bunker.js` (77 linjer)

---------- bunker quays: a tank in its bund, the pump with its meter and hose reel, the sign; someone from the boat holds the nozzle ----------

- **1** bunker quays: a tank in its bund, the pump with its meter and hose reel, the sign; someone from the boat holds the nozzle
  - 3 `buildBunkers()`
  - 9 `addBunker(pt, nb)`
  - 37 `bunkerHere()`
  - 43 `nearestBunker(eye)`
  - 44 `drawBunker(B, eye, VP, T, BMrel)`

## `src/js/view3d/12-skiff.js` (508 linjer)

---------- boat ----------

- **1** boat
- **3** the starter boat: a 19 ft centre-console skiff, modelled in detail
  - 101 `NB()`
  - 111 `seaLook(l, helm)`
  - 115 `lookMesh(look)`
- **122** the people (Folk 2, FB7, steg 125): a look's whole figure as one skinned mesh (vessel3d.js figMesh), or two or three where the
  - 127 `figGrips(ex, sex)`
  - 128 `figOf(K)`
  - 135 `figGl(M, sk)`
  - 136 `figFree(K)`
  - 144 `figCpu(M)`
  - 146 `figBent(c, s, Mb)`
  - 147 `figBend(f, Mb)`
  - 160 `drawFig(f, Mb, M, on)`
  - 172 `nSetup(VP)`
  - 175 `nUni(u, VP)`
  - 181 `wearOn(t)`
  - 182 `wearOff()`
  - 190 `wetTick(key, M, sv, len, beam, top, spd)`
  - 201 `lifeOn(key, M, sv, type, age, keep, spd, G)`
  - 210 `lifeOff()`
  - 214 `bendOn(Fl)`
  - 215 `bendOff()`
  - 218 `drawN(m, M)`
  - 220 `texStrip(Pb, Pt)`
  - 221 `texQuad(P0, P1, P2, P3)`
  - 222 `mkTex()`
  - 223 `upTex(t, cv)`
  - 226 `drawTexQuad(q, tex, M, VP, lit, nrm)`
- **235** the open boats worked by hand: one kit per type
  - 245 `refreshPeople(K)`
  - 258 `useHand(t)`
  - 264 `handKit(t)`
  - 289 `buildSkiff()`

## `src/js/view3d/12b-staal.js` (64 linjer)

---------- the painted steel of the ships (steg 332, docs/planer/bygg-2.md L4, 30.12.2026) ----------

- **1** the painted steel of the ships (steg 332, docs/planer/bygg-2.md L4, 30.12.2026)
  - 39 `staalAsk()`
  - 49 `staalOn(V, M, len, age)`
  - 55 `staalOff()`

## `src/js/view3d/13-instruments.js` (882 linjer)

---------- the skiff's live instruments ----------

- **1** the skiff's live instruments
  - 13 `engineOn()`
  - 14 `paintPlotter()`
  - 69 `dial(g, cx, cy, r, v0, v1, v, a0, a1, ticks, labels, title, redFr…)`
  - 80 `paintGauges(dt)`
  - 99 `paintVhfOn(cv)`
  - 110 `paintVhf()`
  - 114 `placeQ(t)`
  - 117 `drawNames(t, M, VP, liv, nm, port, other, sty)`
  - 138 `buyAt()`
  - 143 `buyShow(nm)`
  - 153 `markCanvas(cv, txt, light, edge)`
  - 160 `markTex(t, liv)`
  - 168 `imgOf(src)`
  - 169 `curLogo()`
  - 170 `logoTexOf(L, img)`
  - 178 `logoQ(t)`
  - 179 `drawLogo(t, M, VP, L, img)`
  - 184 `imgCors(src)`
  - 188 `markQ(t)`
  - 189 `drawMark(t, M, VP, liv)`
  - 193 `callQ(t)`
  - 194 `drawCall(t, M, VP, liv)`
  - 209 `nameCanvas(cv, nm, ink, rv, font, edge)`
  - 238 `nameTex(nm, ink, aspect, mark, font, edge)`
  - 249 `revealTex(nm, ink, aspect, rv, font, edge)`
  - 257 `drawNPCNames(kit, VP)`
  - 271 `paintHand()`
  - 281 `limbM(A, B, r)`
  - 290 `figLive(BMrel, fg)`
  - 302 `armTo(BMrel, W, Sw, Hw, sd, sp)`
  - 320 `skSpot(k)`
  - 330 `skGrid()`
  - 343 `skPath(A, Bp)`
  - 361 `skPathAt(Pt, s)`
  - 367 `skWalkStep(want)`
  - 377 `skWalkDraw(BMrel)`
  - 387 `gunTop(z, side)`
  - 394 `drawSkiff(BMrel, VP, dt, showSkipper, showCrew)`
  - 631 `drawSkiffGlass(BMrel, VP)`
  - 635 `drawScreens(G, M, VP)`
  - 650 `jigRail(t, G)`
  - 683 `drawJigRail(BMrel, VP, t, G, dt)`
  - 718 `drawGlass(m, BMrel, VP)`
  - 737 `drawDrops(m, BMrel, VP, t)`
  - 748 `buildBoat()`
  - 774 `buildFlag()`
  - 786 `flagTex()`
  - 799 `mastTop(G)`
  - 804 `clothInto(a, ph, appW)`
  - 820 `clothNisse(a, ph, appW)`
  - 832 `clothStep(C, t, appW, shape)`
  - 833 `updateFlag(t, appW)`
  - 846 `peerFlagTex(n)`
  - 858 `drawPeerFlags(kit, VP, t, H)`

## `src/js/view3d/14-sea.js` (884 linjer)

---------- sea ----------

- **1** sea
  - 3 `buildPatch()`
  - 32 `seaCell(x, z)`
  - 37 `buildSea()`
- **47** the waves: wind sea and swell from the sea model (03b-sea.js)
  - 61 `specW(L0)`
  - 68 `spreadSd(f, ia)`
  - 76 `waveDTStep(dt)`
  - 82 `updateWaves(dt, H)`
- **167** the near field: the short sea rides with the boat
  - 178 `nfStep()`
  - 220 `nfShift(ex, ez)`
- **230** the boat's own waves (the uniforms of WAKE_GLSL)
  - 237 `wakeTrack(x, z, fx, fz, ds)`
  - 258 `wakeTU(u, ox, oz)`
  - 262 `slowStep(VG, way, dtw)`
  - 274 `wlOf(type)`
  - 324 `restStep(VG, vw, dtw)`
  - 344 `updateWake()`
  - 390 `wakeHFast(x, z)`
- **408** the foam map: the foam the boat and the sea leave in the water (Fysikk 4, F1, 27.10.2026)
  - 430 `foamFree()`
  - 437 `laceBake(N, C)`
  - 451 `laceTex()`
  - 458 `foamInit()`
  - 479 `wavePh()`
  - 489 `foamStep(dt, t)`
  - 559 `foamSplash(Dx, Dz)`
  - 580 `foamNPC(qx, qz, Dx, Dz, gx, gz)`
  - 620 `foamBind(u, t)`
  - 638 `grpAt(i, c, x, z, t)`
- **647** The breaking sea in the view (Ø9 F7, 03b-sea.js): the group the core's rule has on the water near her (brottNear), drawn as one
  - 656 `brvE(x, z)`
  - 657 `brvStep()`
  - 675 `brvSet(u)`
- **707** the sea by the shore (Fysikk 4, F4, 09.11.2026)
  - 722 `shoalPrep(J)`
  - 725 `shoalCell(J, k, land, dd, wall = NaN)`
  - 729 `shoalSweep(J, end)`
  - 743 `shoalPut(J)`
  - 749 `shTex(u, v, out)`
  - 756 `shoalAt(x, z)`
  - 770 `shW(c, SH, out)`
  - 776 `surfK(h)`
  - 778 `surfStep(t)`
  - 784 `shoalBind(u, t)`
- **792** the sea state over the near terrain and the whole map
  - 799 `ssLevel(n, unit)`
  - 801 `ssRect(L)`
  - 802 `ssWork(L, until)`
  - 825 `ssStep(rdt)`
  - 827 `ssBlend(L)`
  - 829 `ssTex(L, x, z, out)`
  - 836 `ssAt(x, z)`
  - 846 `seaQ(S, ren)`
  - 849 `seaDisp(x, z, t, S, fade, SH)`
  - 873 `seaFade(x, z)`
  - 874 `seaH(x, z, t)`
  - 880 `seaHFast(x, z, t)`
  - 882 `shoalHere(x, z)`

## `src/js/view3d/14b-fft.js` (271 linjer)

---------- the short sea from FFT tiles (Bølgene B1, docs/planer/bolgene.md, 12.11.2026) ----------

- **1** the short sea from FFT tiles (Bølgene B1, docs/planer/bolgene.md, 12.11.2026)
  - 13 `fftWorker()`
  - 32 `fftOff(why)`
  - 38 `fftInit()`
  - 59 `fftParams(t)`
  - 81 `fftBlInit()`
  - 98 `fftBlGot(tC)`
  - 105 `fftBlend(now)`
  - 122 `fftGot(D)`
  - 148 `fftKeep(a)`
  - 155 `fftKeepS(bufs)`
  - 164 `fftTrH(x, z, only2)`
  - 182 `fftAt(x, z, lod)`
  - 194 `fftA0()`
  - 197 `fftSyncAt(tw)`
  - 205 `fftStep(t)`
  - 226 `fftBind(u, eye)`
  - 260 `seaShared(u, t)`

## `src/js/view3d/15-env-mooring.js` (253 linjer)

---------- environment ----------

- **1** environment
  - 3 `pal(el)`
  - 12 `wetSet(H)`
  - 28 `computeEnv(H)`
- **74** mooring: in along the quay, then the lines: aft spring first, bow line, stern line, fore spring (and in reverse when casting off)
  - 84 `buildMooring()`
  - 86 `berthNow()`
  - 92 `approach(F, bp, u0, du0)`
  - 103 `pathM(pts)`
  - 108 `pathAt(M, s)`
  - 109 `lieAlongside(dt, bp)`
  - 112 `moorStep(dt, bp, at = dt)`
- **152** where the work with the lines and the fenders is in the view, every frame (OB2): the spell as the view has it ('prep' and 'in' the
  - 155 `moorView(bp)`
  - 165 `moorTick(bp)`
  - 191 `drawCoil(BMrel, P, sd)`
  - 199 `sideX(vt, sx, sd, y, z)`
  - 209 `fendLow(vt, q, sx, sd)`
  - 214 `drawMooring(BMrel, eye, VP, t)`

## `src/js/view3d/16-motion.js` (334 linjer)

---------- boat motion ----------

- **1** boat motion
  - 2 `currentFrac()`
  - 3 `predict(frac)`
- **11** along the route (Jonas 06.10.2026: «båten strengt må følge rutestreken som lages i kartplotteren», «Svingingen kan være
  - 24 `trkBuild(pl, dep)`
  - 51 `trkAt(T, s)`
  - 57 `trkProj(T, x, z, s0, back = 30)`
  - 67 `trkOn()`
  - 83 `trkHaltNeed()`
  - 88 `trkStep(dt, pr)`
  - 130 `dynSoon()`
  - 133 `dynFollow(dt)`
  - 141 `updateBoat(dt, t, frac, rdt)`
- **250** the hull in the sea: buoyancy per section (Fysikk 4 F2, 07.11.2026; docs/planer/fysikk-4-sjo-og-skrog.md, Jonas' choice 2B)
  - 266 `hullSea(G, Bs, t, tf, dt)`
  - 290 `hullMove(dt, b, rdt)`
  - 310 `slamLog(v)`
- **319** particles
  - 323 `spawn(x, y, z, vx, vy, vz, life, g)`
  - 325 `drawPts(n, mode, VP, col, size, round, off, mx)`

## `src/js/view3d/17-draw.js` (433 linjer)

---------- drawing ----------

- **1** drawing
  - 2 `litSetup(VP)`
  - 8 `drawLit(m, M, hole)`
  - 17 `terProg(q)`
  - 36 `dryIdx(m, thr)`
  - 52 `dryThr(eye, near)`
  - 76 `dtmFree()`
  - 81 `dtmBlocksOf(ix0, iz0)`
  - 149 `dtmStep()`
  - 176 `drawTerrain(TM, eye, VP, near)`
  - 206 `buildGround()`
  - 217 `maskOr(J, x, z)`
  - 218 `groundStep()`
  - 262 `buildLandMask()`
  - 289 `lmSjo(g, x0, z0, sx, k)`
  - 296 `lmStep()`
  - 348 `skyMask(eye, Vm, fov, asp, farZ)`
  - 359 `seaRing(u, eye, y, R, Hl)`
  - 376 `drawSea(VP, eye, t, far, drop)`

## `src/js/view3d/17b-inland-water.js` (152 linjer)

---------- the fresh water: lakes, ponds, rivers, streams and waterfalls (G2 of docs/planer/grafikk-natur-og-miljo.md) ----------

- **1** the fresh water: lakes, ponds, rivers, streams and waterfalls (G2 of docs/planer/grafikk-natur-og-miljo.md)
  - 26 `waterData(tx, ty)`
  - 42 `waterMesh(P, A)`
  - 82 `waterNear(W, ex, ez)`
  - 110 `freeWater(m)`
  - 114 `updateWater(eye)`
  - 131 `staleWater(pk)`
  - 135 `drawWater(VP, eye)`

## `src/js/view3d/17c-trees.js` (103 linjer)

---------- the trees (G4 of docs/planer/grafikk-natur-og-miljo.md) ----------

- **1** the trees (G4 of docs/planer/grafikk-natur-og-miljo.md)
  - 12 `treeExt()`
  - 14 `treeModels()`
  - 39 `treeSpecies(needle, x, z, y, h, r)`
  - 47 `treeChunk(c, key, occ, snowy)`
  - 55 `treePlant(c)`
  - 73 `treeFree(c)`
  - 75 `treeSeasonU()`
  - 79 `drawTrees(VP, eye)`

## `src/js/view3d/17d-vind.js` (96 linjer)

---------- the wind turbines and the power lines over the sea (G7 of docs/planer/grafikk-natur-og-miljo.md) ----------

- **1** the wind turbines and the power lines over the sea (G7 of docs/planer/grafikk-natur-og-miljo.md)
  - 11 `vindModels()`
  - 37 `vdGround(x, z, now)`
  - 43 `vdSpan(s, now)`
  - 51 `vdBuild(eye, now)`
  - 71 `drawVind(VP, eye, dt, far)`

## `src/js/view3d/17e-life.js` (174 linjer)

---------- life in the landscape (G9 of docs/planer/grafikk-natur-og-miljo.md) ----------

- **1** life in the landscape (G9 of docs/planer/grafikk-natur-og-miljo.md)
  - 13 `lifeModels()`
  - 26 `lifeCls(x, z)`
  - 34 `lifeGrid(eye, g, R, salt, f)`
  - 38 `lifeBuild(eye, now)`
  - 99 `roadAt(xs, zs, cum, s)`
  - 103 `drawLife(eye, t, VP)`
  - 146 `lifePts(VP, eye, t, far)`

## `src/js/view3d/17f-near.js` (92 linjer)

---------- the near field on land (G8 of docs/planer/grafikk-natur-og-miljo.md) ----------

- **1** the near field on land (G8 of docs/planer/grafikk-natur-og-miljo.md)
  - 12 `nearModels()`
  - 33 `nearSquare(i, j)`
  - 61 `drawNear(VP, eye, t)`
  - 62 `drawNear0(VP, eye, t)`

## `src/js/view3d/17g-marina.js` (71 linjer)

---------- the small-boat harbours (G10 of docs/planer/grafikk-natur-og-miljo.md) ----------

- **1** the small-boat harbours (G10 of docs/planer/grafikk-natur-og-miljo.md)
  - 9 `marinaModels()`
  - 27 `marinaBuild(eye, now)`
  - 59 `drawMarinas(eye, t, VP)`

## `src/js/view3d/17h-shore.js` (93 linjer)

---------- the beaches, the shingle and the cliffs by the sea (G10 of docs/planer/grafikk-natur-og-miljo.md) ----------

- **1** the beaches, the shingle and the cliffs by the sea (G10 of docs/planer/grafikk-natur-og-miljo.md)
  - 8 `shoreData(tx, ty)`
  - 71 `updateShore(eye)`
  - 86 `staleShore(pk)`
  - 87 `drawShore(VP)`

## `src/js/view3d/17i-rocks.js` (181 linjer)

---------- the skerries (Ø13 K4, docs/planer/kartrelease-o13.md; the rest of G10, 11.11.2026) ----------

- **1** the skerries (Ø13 K4, docs/planer/kartrelease-o13.md; the rest of G10, 11.11.2026)
  - 28 `rockShape(qx, qy)`
  - 37 `rockPoint(S, ang, s, out)`
  - 49 `rockCol(S, x, y, z, out)`
  - 80 `updateRocks(eye)`
  - 114 `drawRocks(VP, eye)`
  - 139 `drawRockFoam(VP, eye, t)`
  - 175 `rocksInfo(ax, az)`

## `src/js/view3d/17j-skygger.js` (180 linjer)

---------- the shadows of houses, quays, boats and people (steg 322, docs/planer/bygg-2.md L1) ----------

- **1** the shadows of houses, quays, boats and people (steg 322, docs/planer/bygg-2.md L1)
  - 36 `shProg(P, src)`
  - 38 `shCopy(A, B)`
  - 45 `shUpgrade(e)`
  - 56 `shMapTex()`
  - 63 `shStart()`
  - 75 `shNext()`
  - 77 `shLayer(i, fn)`
  - 83 `shAxes(d)`
  - 86 `shVP(A, eye, R)`
  - 90 `shSet(u)`
  - 91 `shMesh(m, M, P)`
  - 99 `shStill(A, eye, R, VP)`
- **107** what moves: the frame's own draw calls, noted
  - 112 `shNote(m, M, Mb)`
  - 117 `shRec(on, eye)`
  - 122 `shMove()`
  - 137 `gfxProve(T, sec, on, wait, rdt, now)`
  - 149 `shFrame(eye, dt, rdt)`

## `src/js/view3d/17k-havneliv.js` (121 linjer)

---------- life in the harbour (steg 331, L3 of docs/planer/bygg-2.md) ----------

- **1** life in the harbour (steg 331, L3 of docs/planer/bygg-2.md)
  - 14 `moneSpots(P)`
- **31** the stockfish racks (hjell)
  - 42 `hjellVed()`
  - 46 `hjellIn(c, key, occ)`
  - 58 `hjellBygg(W, F, x, z, a, s)`
  - 68 `hlivHus(eye, R)`
  - 77 `maakePose(s, h, t, wd)`
  - 85 `drawHavneliv(eye, t, VP, H)`

## `src/js/view3d/17l-speil.js` (79 linjer)

---------- the harbour and the boat mirrored in the sea (steg 333, L5 of docs/planer/bygg-2.md) ----------

- **1** the harbour and the boat mirrored in the sea (steg 333, L5 of docs/planer/bygg-2.md)
  - 25 `speilStart()`
  - 36 `speilTex()`
  - 47 `speilVP(P, Vm, h)`
  - 54 `speilFrame(eye, V, fov, asp, TM, BMrel, rdt)`
  - 65 `speilDraw(eye, VP, TM, BMrel)`
  - 77 `speilSet(u)`

## `src/js/view3d/18-setup.js` (327 linjer)

---------- setup ----------

- **1** setup
  - 45 `seaMarksSettle()`
  - 118 `prep()`
  - 119 `initGL(pre)`
  - 262 `init()`
  - 305 `anchorAlarm3d(kind)`
  - 308 `sayBoat(id, txt)`
  - 310 `sayWorker(pid, idx, nm, no, en)`
  - 314 `crewFx3d(c, kind, o)`
  - 316 `say3d(c, no, en)`
  - 320 `buildLabels()`
  - 321 `resize()`

## `src/js/view3d/19-wildlife-npc.js` (375 linjer)

---------- wildlife ----------

- **1** wildlife
  - 2 `bodyLoft(m, L, R, prof, col, belly, y0)`
  - 6 `buildWild()`
  - 47 `wildSpawn(t)`
  - 64 `blow(x, y, z)`
  - 65 `drawWild(eye, t, dt, M0)`
- **119** the seabird feeding flocks (steg 182; core/12s-fugl.js says where and when, this draws the birds)
  - 132 `flkSplash(x, y, z, k, up)`
  - 136 `flkBird(K, R, Mb, a1, a2, sw)`
  - 144 `flkWings(t, f, hz, amp, on, ph)`
  - 151 `flkPose(sp, f, i, c, R, t)`
  - 220 `drawFlocks(eye, t, dt, H, VP)`
  - 263 `drawFlockSplash(VP, eye, dt)`
  - 272 `drawBlows(VP, eye, dt)`
- **282** other vessels
  - 283 `shipHull(m, L, B, D, F, hull, bottom, deck)`
  - 290 `windows(m, x0, x1, y, z, h, col, sideX)`
  - 291 `buildNPC()`
  - 321 `pvm(t, liv)`
  - 335 `pvmHull(t, liv, tier)`
  - 346 `ownTier(t, M)`
  - 358 `personMesh(kind, look, key)`
  - 371 `people()`

## `src/js/view3d/20-trawl-seine.js` (616 linjer)

---------- the trawl (tools/boats/tral60.py; Jonas 06.10.2026: «en tråler har slike tråldører på hekken som senkes i havet ved

- **1** the trawl (tools/boats/tral60.py; Jonas 06.10.2026: «en tråler har slike tråldører på hekken som senkes i havet ved
  - 8 `trawlKit(t)`
  - 15 `ropeKit()`
  - 22 `alongM(A, d)`
  - 29 `trawlState(now)`
  - 38 `drawTrawl(t, A, BMrel, now, stO)`
- **63** the purse seine (tools/boats/not75.py; Jonas 06.10.2026: «Denne kan både bruke ringnot og trål og trenger dermed
  - 69 `seineState(now)`
  - 79 `drawSeine(t, A, BMrel, VP, now, stO)`
  - 121 `footsOf(A, me)`
  - 122 `drawDeckCrew(BMrel, eye, VP, t, G)`
  - 249 `spHold(f)`
  - 252 `deckWork(G)`
  - 260 `drawHelmKit(BMrel, eye, G)`
  - 272 `sailOf(t)`
  - 273 `drawSail(t, M, set)`
  - 277 `drawHatch(t, G, M, k)`
  - 284 `shipCraneOf(t)`
  - 285 `shipCraneAim(C, pose)`
  - 292 `drawShipCrane(t, G, M, pose)`
  - 302 `drawVessel(t, G, BMrel, VP, skipper, ncrew, onDeck, liv, named)`
  - 347 `npcGear(n)`
  - 359 `npcGearT(n)`
  - 381 `npcKB(t, lod, liv)`
  - 389 `nkbCap()`
  - 397 `npcMesh(n, lod)`
  - 412 `npcWarm(eye)`
  - 429 `seineAnch(G)`
  - 439 `npcClock(Hf)`
  - 447 `npcHead(n, t)`
  - 462 `npcFollow(n, t)`
  - 481 `npcRev(n)`
  - 490 `npcPhase(id)`
  - 495 `kvDraw(n, eye, t)`
  - 503 `kvRibDraw(n, R, G, M, eye, t)`
  - 529 `npcFrame(H)`
  - 530 `drawNPC(eye, t, H, VP)`
  - 591 `npcCrewDraw(n, K, eye, t)`

## `src/js/view3d/21-rescue-anchor.js` (256 linjer)

---------- the rescue boat (tools/boats/redning.py) and its tow line, where core/05-vessels.js towPose says ----------

- **1** the rescue boat (tools/boats/redning.py) and its tow line, where core/05-vessels.js towPose says
  - 4 `drawTowLine(BMrel, VP)`
- **14** the boat's own anchor (tools/deck/anker.py, core/06e-anchor.js; Jonas 21.10.2026)
  - 27 `frameM(o, z, up, s)`
  - 29 `drawMany(m, Ms)`
  - 31 `ancMesh(bw)`
  - 36 `ancStow(F, P, bw, L)`
  - 47 `rodePts(A, F, Lr, n)`
  - 60 `rodeDraw(pts, dm, rope, wy, Lr, CH, M)`
  - 82 `ancSplash(x, y, z, n, up)`
  - 85 `drawNPCAnchor(n, K)`
  - 89 `drawAnchor(BMrel, eye, VP, t)`
- **138** man overboard (Ø11.6, core/14b-sikkerhet.js): the person in the water, the lifebuoy with its light and its smoke, and the
  - 148 `mobKitBack()`
  - 150 `mobLook(M)`
  - 155 `drawMob(BMrel, eye, VP, t)`
  - 217 `drawMobLights(VP, t)`
  - 227 `buildRescue()`
  - 233 `drawRescue(BMrel, eye, VP, t)`
  - 248 `drawRescueLights(VP, t)`

## `src/js/view3d/22-docks-air.js` (425 linjer)

---------- the coast harbours' floating docks and mooring buoys (core/05-vessels.js moorHarbour, tools/harbour/brygge.py) ----------

- **1** the coast harbours' floating docks and mooring buoys (core/05-vessels.js moorHarbour, tools/harbour/brygge.py)
  - 5 `buildDocks()`
  - 14 `quayFill()`
  - 25 `drawDocks(eye, t, VP)`
- **83** the floating docks among the packs' piers (01c-vec.js flyteTile, tools/harbour/brygge.py; tilbakemelding #94)
  - 96 `floatFree(k)`
  - 97 `floatJob(t, FD, solid)`
  - 148 `drawFloats(eye, t, VP)`
- **166** aircraft (tools/air/fly.py) where core/05c-air.js airStates puts them, within about 15 km of the eye
  - 168 `buildAir()`
  - 173 `drawAir(eye, t, H, VP)`
  - 187 `drawAirLights(VP, t)`
- **197** Christmas (steg 277; core/05c-air.js JULA): the trees on the quays and at the mastheads, and Santa's sleigh
  - 203 `buildJula()`
  - 236 `julaSpot(U)`
- **248** the parcels in the sea and the nisse in the harbour (steg 296; core/05c-air.js JULP, ui/06d-season-folk.js JULUI)
  - 251 `drawPakker(eye, t, ms, Z)`
  - 261 `julaPlass(N, U, nok)`
  - 279 `drawNisse(eye, t, ms, Z, VP)`
  - 295 `drawJula(eye, t, VP)`
  - 323 `drawJulaLights(VP, eye, t)`
  - 345 `drawNPCGlass(VP)`
- **346** the lanterns in thick weather (Ø11.2; sjøveisreglene rule 20 c and vedlegg I, read 06.11.2026)
  - 352 `lanternFog()`
  - 353 `lampFade(d, kind, L, LF)`
  - 369 `lampArc(M, lp, lk)`
  - 383 `lampsMore(L3, st, len)`
  - 394 `lampOut(q)`
  - 395 `drawNPCLights(VP)`

## `src/js/view3d/23-camera-frame.js` (104 linjer)

---------- the chase camera stays out of solid things ----------

- **1** the chase camera stays out of solid things
  - 7 `camSolid(x, z, sx, sz, ry, y0, y1, tag)`
  - 14 `camBuildings(key)`
  - 22 `camBld(B, idx, tag)`
  - 33 `camDropTag(tag)`
  - 36 `camFree(o, e)`
  - 59 `camInside(x, y, z)`
  - 66 `compassStrip(W, H, dpr)`
  - 81 `compassDraw(az, p)`
- **94** frame
  - 98 `fpsEl()`

## `src/js/view3d/24-cinema.js` (899 linjer)

---------- your own eyes (steg 299, FP1, Jonas 26.12.2026; docs/planer/forsteperson.md) ----------

- **1** your own eyes (steg 299, FP1, Jonas 26.12.2026; docs/planer/forsteperson.md)
  - 18 `ownHead(PZ, sk, at, Bm, me)`
  - 25 `ownEye(rdt)`
  - 54 `ownPlace(st)`
  - 63 `ownMarks(Bm, VP, yaw, at)`
- **69** cinema (the user's wish 03.10.2026; a director of fourteen shots 01.11.2026)
  - 92 `kinoLand()`
  - 99 `kinoSight(a, b)`
  - 104 `kinoWant(K, t, B)`
  - 150 `kinoOk(K, t)`
  - 160 `kinoMake(type, t, land)`
  - 180 `kinoNext(t, want, why)`
  - 198 `kinoCam(t, rdt)`
  - 227 `introStart(sec)`
- **233** the picture watched (02.11.2026; Jonas: «Det er viktig at vi fanger opp så mye potensielle feil som oppstår så fort som
  - 252 `gfxErr(msg, ctx)`
  - 257 `glReport(e, tag)`
  - 263 `glProbe(tag)`
  - 271 `gfxStart(now)`
  - 280 `gfxJudge(px, day, vis)`
  - 287 `gfxPix(j)`
  - 294 `gfxNaN(eye, VPn)`
  - 304 `gfxEnd(now, eye, VPn, W, Hh)`
  - 347 `frameClock(raw)`
  - 363 `frame()`
  - 370 `frame0()`
  - 611 `snapTake()`
  - 616 `drawRoute(VP, eye)`
  - 639 `driftSpray(VP, eye, dt, t, col)`
  - 666 `drawSmoke(VP, eye, BM, dt)`
  - 707 `scupperWater(VP, eye, BM, dt, t, col)`
  - 741 `splashFoam(x, z, r, a)`
  - 743 `drawEffects(VP, eye, BM, dt, t)`
  - 881 `updateLabels(VP, eye, W, Hh)`

## `src/js/view3d/25-controls.js` (307 linjer)

---------- controls ----------

- **1** controls
  - 4 `camLook(dx, dy)`
  - 12 `ownAhead()`
  - 17 `studioHud()`
  - 27 `paintView(on)`
  - 32 `paintAim(C, yawW)`
  - 43 `tryView(k)`
  - 44 `hoist(k)`
  - 46 `tryEq()`
  - 52 `liftY(k)`
  - 56 `showroom(type)`
  - 69 `show(on, auto)`
  - 89 `bench(ks, ns)`
  - 112 `benchPeers(n)`
- **139** the profile (#prof, F1)
  - 149 `pqInit()`
  - 157 `pqPoll()`
  - 166 `profBegin(rdt, j0)`
  - 169 `profMark(k)`
  - 173 `profEnd()`
  - 183 `prof(sets)`
