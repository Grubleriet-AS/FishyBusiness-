"""Runs the tests and sums them up. Only what is needed: while building, the tests for the files you changed; everything only
before publishing.

  python3 tests/run.py changed            the tests that cover the files changed since the last commit (while building)
  python3 tests/run.py smoke test ...     just the tests you name
  python3 tests/run.py full               the whole regression (before publishing)
  python3 tests/run.py full --3d          the same with 3D drawn in every test
  python3 tests/run.py historikk         per test: runs, red, the pattern (OPOOP), from tests/historikk.tsv (in git) and the regressions' copies
  python3 tests/run.py utenfor            the test scripts in tests/ that are in none of the lists (D3, LITE, SOLO), so never run
  node tests/unit/run.mjs                 the unit tests of the core alone (run.py runs them first when src/js/core/ changed)

The tests that do not look at 3D run with KYST_LITE=1: the game runs as before, but no 3D frame is drawn (#no3d), and that is
most of the time a test takes with SwiftShader. They run two at a time, first. Then the 3D tests (and tut.py, which draws 3D)
run one after the other with nothing beside them: SwiftShader's frames stall under any other load, so a 3D test beside the others
timed out on clicks and screenshots (03.10.2026). The tests that measure milliseconds (SOLO) run alone at the end. Each test's whole output lands in tests/out/logs/<test>.txt.

A test fails on a FEIL line, a Python error, a time-out, page errors, or what that test must end with (trip2 in port, tut.py with
"tut": 0, dbg23o with no output). The tests that print numbers to be read (the calibration, selltest, hailltest) are marked LES,
with their last lines shown."""
import os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOGS = os.path.join(HERE, 'out', 'logs')
os.makedirs(LOGS, exist_ok=True)

# draw 3D: they look at the 3D view itself (frames, camera, quays, cranes, pumps)
D3 = ['pubfolk', 'pubfolk2', 'sportest', 'krengtest', 'pikseltest', 'lemmer', 'folk2deck', 'sjobein', 'flaggshot', 'monster', 'fellessjo', 'fintest', 'seabedtest', 'sunshot', 'havshot', 'kaishot', 'signcoast', 'signtest', 'sp44shot', 'trytest', 'gfxtest', 'benchshot', 'profshot', 'f1test', 'havnshot', 'lifeshot', 'wetshot', 'vindshot', 'treeshot', 'wakeshot', 'anchor3d', 'skytest', 'jigshot', 'naust3dtest', 'pubtest', 'helmjit', 'anchorlight3d', 'saytest', 'yardtest', 'dbg23o', 'trackfollow', 'tral3d', 'seatrytest', 'sitetest', 'coast3d', 'ultratest', 'camtest', 'moortest', 'landtest', 'bunkertest', 'heattest', 'vessel3d', 'unittest', 'sea3d', 'teleport3d', 'lighttest', 'kinotest', 'haultest', 'vectest', 'potshot', 'aurorashot', 'skoddeshot', 'deckshot', 'workshot', 'brotest', 'svalbardtest', 'qdowntest', 'h2dshot', 'hull3d', 'h3dshot', 'skumkant', 'stromshot', 'merkeshot', 'nearedge', 'brottshot', 'sprelltest', 'dekk125d', 'stamper3d', 'driftwake']
LITE = ['nabobruk', 'kystpakketest', 'baatbytte', 'omstart', 'egnsei', 'lasterom', 'flatefangst', 'bifangstord', 'esctest', 'radarforklaring', 'salgskatt', 'mannskapsordre', 'ordredekk', 'mannskapflytt', 'telefontilbake', 'rutestopp', 'lagringtest', 'fangstboot', 'vederlagvarsel', 'trinntest', 'romtest', 'kvotemaal', 'navntest', 'vervtest', 'vakttest', 'nedetest', 'kalendertest', 'planhjem', 'havnstengt', 'd4dorer', 'jobbstripe', 'telefonflate', 'stromtest', 'skagtest', 'sor62test', 'gatetest', 'jukseboot', 'kotest', 'driftsplan2kyst', 'megletest', 'kvotemarkedtest', 'boostklokke', 'draftlooptest', 'bootgtest', 'skipdrift', 'haillplass', 'colregtest', 'rttest', 'vhftest', 'istest', 'lybtest', 'havtur', 'snokrabbetest', 'krabbefabrikktest', 'autolinetest', 'fabrikktest', 'havplantest', 'sonetest', 'uketest', 'kystkarttest', 'havflaate', 'etikett', 'sponsor2test', 'sponsortest', 'markettest', 'nettest', 'itemcardtest', 'kystvakttest', 'lagtest', 'eventtest', 'boktest', 'lotttest', 'skattetest', 'driftsplan2test', 'driftsplan2ui', 'driftsplan2map', 'driftsplan2gui', 'slidertest', 'anchorswing', 'selfcrew', 'crewclip', 'regmarktest', 'dockrow', 'hulltest', 'dyntest', 'crewlifetest', 'crewwalk', 'walktest', 'tabtest', 'navbarshot', 'skiptest', 'synctest', 'installtest', 'looktest', 'hbtest', 'naustclear', 'rectest', 'ptowtest', 'seaworktest', 'hailtest', 'gbtest', 'sharetest', 'friendtest', 'searchtest', 'savestest', 'caretest', 'yardupgtest', 'jigalongtest', 'heatgeartest', 'anchortest', 'plantsaytest', 'cashfxtest', 'autonavtest', 'placetest', 'sidetab', 'guidetest', 'stedertest', 'icestep', 'heatpick', 'peergear', 'turtest', 'posttest', 'merketest', 'fartstidtest', 'maletest', 'climtest', 'sqltest', 'cloudtest', 'errtest', 'guesttest', 'kjoptest', 'regnrtest', 'r4test', 'tutdrift', 'tutfull', 'worldtest', 'pushtest', 'feedbacktest', 'hudtest', 'obstest', 'marktest', 'rorbutest', 'admintest', 'tut', 'starttest', 'seasontest', 'uishots', 'quotatest', 'rulestest', 'npctest', 'havntest', 'keeptest', 'tidetest', 'trip2', 'docktest', 'booktest', 'decktest', 'geartest', 'loretest', 'tattest', 'towtest', 'airtest', 'fleet2test', 'fleet3test', 'opsowntest', 'routetest', 'naustleia',
        'shoptest', 'selltest', 'timetest', 'worktest', 'vesseltest', 'adminbuytest', 'fuelcal', 'bunktest', 'lanterntest', 'streaktest', 'fixtest', 'hailltest', 'harbourtest', 'simday', 'calib', 'kvtest', 'progweek', 'seatest', 'stabtest', 'projtest', 'boottest', 'maptest', 'mig2test', 'charttest', 'helmtest', 'kontrolltest', 'soundtest', 'sleeptest', 'pwatest', 'bktest', 'ordtest', 'kartlegging', 'roetest', 'mannskapshot']
# they measure milliseconds, so they run alone at the end, when nothing else takes the CPU
# driftsplan2test (Ø2 05.11.2026): S9 compares an open run with a closed one, and under load the sim tiles come in between other frames, so
# the catch differs (kg 12 % apart beside another test, 0.3 % alone; 62 OK alone): it runs alone too
# the session hooks and the deny list in .claude/ (Ø17, 06.11.2026): no browser, about a second. On a line of its own, so the sessions
# that add tests to LITE above do not meet it in a merge
LITE += ['hooktest']
# yellow legs at the start (17.11.2026): the dialog, «La Autonav legge ruta» (draftToLeia) and «Kast loss likevel»
LITE += ['utryggtest']
LITE += ['profiltest']   # topplista og profilen ved lanseringen (16.11.2026)
LITE += ['navnsok']   # the chart's names from a pack of their own, for the search in the chart plotter (issue #1082)
LITE += ['hopptest']   # hopp over resten av ruta, kjernen (HO1, steg 104)
LITE += ['brottaar']   # brottsjøen gjennom et år på tre steder (Ø9 F7; trenger hele kysten)
LITE += ['lagrefeiltest']   # the save to the account when the cloud fails (klynge:471787f3, PR #127, 18.11.2026)
LITE += ['meglerside']   # Kystmegleren and Kvote → Marked: 20 at a time, drawn only on a change (issue #1083)
LITE += ['lagerfulltest']   # the device's storage full: cleared, the account gets the game from the page, the player is told (steg 227, 11.12.2026)
LITE += ['planstartkai']   # the plan started at a quay that is not its home has the ways from there (06h-plan2-engine.js plan2Make, 25.11.2026)
LITE += ['planflerestamper']   # gear bought after the plan was made is shared out at the next Start (06k-plan3.js plan3Grown, tilbakemelding 1125, D4-1b)
LITE += ['fdownadm']   # the fished-down sea for admins only, behind the Admin app's switch, off by default (Jonas 14.12.2026)
LITE += ['toppliste']   # the leaderboard: at most 500 rows, fresh places further down (issue #1084)
# OPP1 (07.11.2026): the knives and the gaff in tiers at the tackle shop
LITE += ['opptest']
LITE += ['lag2test']   # the Fiskarlag app: the players' own lags (Fiskarlag 2 FL1, steg 198)
LITE += ['lag2avt']   # the lag's agreements with the fish plants (Fiskarlag 2 FL3, steg 200)
LITE += ['stilletegning']   # an answer in the background that changes nothing writes nothing in the phone (issue #1085)
LITE += ['lag2hjelp']   # «Be laget»: ice, bait and mending between the members of a lag (Fiskarlag 2 FL7, steg 205)
LITE += ['lag2fadder']   # the link into a lag and the fadder of a new member (Fiskarlag 2 FL8, steg 206)
LITE += ['lag2coop']   # quota cooperation between two members of a lag (Fiskarlag 2 FL4b part B, steg 202)
LITE += ['lag2uke']   # the lag's week and the leaderboard of the lags (Fiskarlag 2 FL4, steg 201)
LITE += ['lag2liga']   # the league of the lags: the tab «Liga», the division by the lag's name (Fiskarlag 2 FL5, steg 203)
LITE += ['lag2kanal']   # the lag's channel and the lag on the chart (Fiskarlag 2 FL2, steg 199)
LITE += ['vhfaudio']   # the VHF's talk, the sound: microphone, Opus/ADPCM, the frames, the VHF's sound (steg 207, VHF1)
LITE += ['radartest']   # the radar's picture on the chart plotter and Autonav in fog with it (steg 181)
D3 += ['fugletest']   # the seabird flocks: the measurement and the birds in 3D (steg 182)
D3 += ['gl1test']   # the fall back to WebGL 1 and «Prøv full grafikk igjen» (07.12.2026)
LITE += ['havkart']   # an ocean vessel in the chart: places she is not sent to are toned down and say why (steg 142, 28.11.2026)
LITE += ['autonav2']   # Autonav 2.0 behind #autonav2: the plan onto banes at «Kast loss» (steg 143, 17d-styr.js)
LITE += ['driftsplan3test']   # Driftsplan 3, ringen og redskapet (DP3-1, steg 129)
LITE += ['fetchsaves']   # lagringsportens henting i små biter (slippet 21.11.2026 stoppet på tidsavbrudd)
LITE += ['planlaas_ui']   # driftsplanen låst på «Lager planen …» etter lasting (tilbakemelding 220, 21.11.2026)
# (15.11.2026, testeffektiviseringen: two tests that stood in COVER but in no list, so a full run never had them)
LITE += ['kartkorridortest', 'legmemotest']
LITE += ['kvfulltest']   # åpen gruppes tillegg og «Torskekvoten er full» i Kvote-appen (KV1, steg 148)
LITE += ['vederlagtest']   # vederlaget bare for det som ikke var tilsiktet, ved levering (steg 161, V1)
LITE += ['korrtest']   # an admin's correction: a vessel purchase undone in the game (fixes, 26.11.2026)
LITE += ['pokertest']   # poker mot NPC ved kortbordet i puben (Puben 2 P3, steg 194)
LITE += ['anvtreff']   # fangsten: det spillernes båter kommer borti (autonav-rutinen, 18.11.2026)
# Scripts in tests/ that are tools run by hand, not tests (15.11.2026): measurements and balance runs (the regression routine runs
# fiskeplay and the others itself), pictures of one boat model or one place for the docs, the people's clips, and tutcoast (the whole
# coast, 15 min). run.py never runs them; «utenfor» lists what is in none of D3, LITE, SOLO or HAND, which should be nothing
HAND = ['allpairs', 'animshot', 'artsbatshot', 'berth3d', 'berthtest', 'charm', 'coneshot', 'crewtest', 'fasit', 'fasit_ref', 'finshot', 'fiskeplay', 'fleet1mig',
        'fleet1test', 'folk2boats', 'folk2diag', 'folk2klipp', 'folk2live', 'folk2poses', 'havnmaal', 'sormaal', 'hs11shot', 'hs35shot', 'hu11shot', 'hullshot',
        'karland', 'karshot', 'kvshot', 'ky15shot', 'leiaprobe', 'luck2', 'lybshot', 'ma36shot', 'mannskapsplay', 'mediekortshot', 'mobrate',
        'motion2', 'motiontest', 'npcmaal', 'npcshot_skip', 'ombord', 'p31shot', 'r38shot', 'scuppershot', 'shot', 'skiffshot', 'sn26shot',
        't23shot', 'terrpair', 'terrshot', 'tutcoast', 'uiplay',
        'fangstlik']   # (steg 266 FM1: the same plan played in up to 15 ways, open, closed, slow map, throttled; 20-60 min, docs/planer/fangst-lik.md)
SOLO = ['routetest', 'heattest', 'landtest', 'charttest', 'driftsplan2test']
VECB = ['autonav2', 'havnstengt', 'kaishot', 'driftsplan2kyst', 'havshot', 'npctest', 'havntest', 'lybtest', 'havtur', 'vectest', 'svalbardtest', 'lifeshot', 'havnshot', 'havflaate', 'etikett']   # need dist-vec/ with the vec packs; run.py builds it once before them (KYST_VEC_BUILT)
READ = {'selltest', 'hailltest', 'simday', 'calib', 'kvtest', 'progweek', 'seatest'}
# (teleport3d: twelve places since H1b R3, minutes each at 0.3 frames a second in SwiftShader; 900 s reached six, Ø2 05.11.2026)
LONG = {'dekk125d': 2400, 'stamper3d': 3600, 'brottshot': 2700, 'sprelltest': 1500, 'stromshot': 2400, 'stromtest': 1500, 'havplantest': 2400, 'driftsplan2kyst': 1800, 'teleport3d': 3600, 'driftsplan2gui': 1200, 'signcoast': 1800, 'signtest': 1500, 'sp44shot': 2700, 'tut': 3600, 'deckshot': 2400, 'workshot': 1800, 'vessel3d': 4500, 'sea3d': 4500, 'vectest': 1500, 'svalbardtest': 1800, 'havntest': 1500, 'lybtest': 1500, 'havtur': 4800, 'havshot': 3000, 'kinotest': 1500, 'heattest': 3600, 'trackfollow': 3300, 'vindshot': 2400, 'wetshot': 2400, 'treeshot': 1500, 'lifeshot': 2400, 'havnshot': 2400, 'wakeshot': 1500, 'driftwake': 1500, 'hull3d': 3300, 'skumkant': 1500, 'merkeshot': 3600, 'coast3d': 1500}   # SwiftShader can take ~40 s for one 3D screenshot; sea3d takes 27
# not in D3, but they draw 3D all the same (tut.py plays the first trip with the 3D view), so they run in the 3D lane
DRAWS3D = {'tut', 'markettest'}   # (markettest: the moment a boat is bought, in 3D on its own page; steg 28)
# steg 28: the counties of the ports for the media card (tools/regions/fylke.py, tests/unit/regions.test.mjs) and the pictures of the
# formats (tests/mediekortshot.py, a tool run by hand against the demo build, so in none of the lists), which build.mjs puts in the admin page
COVER_28 = {'tools/regions/fylke.py':['admintest'], 'tools/regions/fylke.json':['admintest'], 'tests/unit/regions.test.mjs':['admintest'], 'tests/mediekortshot.py':[],
            'docs/sponsor/format.json':['admintest'], **{'docs/sponsor/format-%s.jpg' % _n:['admintest'] for _n in ('banner', 'design', 'vare', 'annonse', 'jakke')}, 'src/js/view3d/25-controls.js':['markettest'], 'src/js/view3d/13-instruments.js':['markettest'], 'src/js/view3d/24-cinema.js':['markettest', 'pikseltest'], 'build.mjs':['admintest']}
MUST = {'trip2': ('"st":"port"', 'ender ikke i havn'), 'tut': ('"tut": 0', 'veiledningen er ikke ferdig')}
# which tests cover which file: «changed» runs these for the files in the diff. A file not listed runs trip2; texts and docs run nothing
COVER = {'tests/pikseltest.py':['pikseltest'], 'tests/kartkorridortest.py':['kartkorridortest'], 'tests/legmemotest.py':['legmemotest'], 'tests/bootgtest.py':['bootgtest'], 
  'src/js/ui/phone/14-act.js':['docktest', 'turtest', 'teleport3d', 'adminbuytest', 'opptest'],
  'src/js/ui/phone/13-mannskap-bank-meld.js':['skattetest', 'lotttest', 'boktest', 'skiptest', 'docktest', 'opptest', 'vesseltest'],
  'src/js/ui/phone/12-utstyr-redskap.js':['autolinetest', 'shoptest', 'geartest', 'itemcardtest', 'opptest'], 'src/js/ui/05a-itemcard.js':['itemcardtest', 'shoptest', 'opptest'], 'tests/itemcardtest.py':['itemcardtest'], 'tests/opptest.py':['opptest'], 'tests/nettest.py':['nettest'], 'src/js/ui/phone/13b-nettet.js':['nettest', 'itemcardtest', 'shoptest', 'opptest'], 'src/js/core/10c-pick.js':['nettest'],
  'src/js/ui/phone/11-rederi.js':['boktest', 'fleet3test', 'fleet2test', 'megletest'],
  'src/js/ui/phone/10-fartoy.js':['krabbefabrikktest', 'fabrikktest', 'fleet3test', 'vesseltest', 'adminbuytest', 'havtur', 'markettest', 'opptest'], 'tests/adminbuytest.py':['adminbuytest'],
  'src/js/ui/phone/09-vaer-post-salg-redning.js':['krabbefabrikktest', 'posttest', 'shoptest'],
  'src/js/ui/phone/08-home-papers-merker.js':['telefonflate', 'kystkarttest', 'merketest', 'docktest', 'kystvakttest', 'sonetest'],
  'src/js/ui/phone/07-patch.js':['docktest'],
  'src/js/ui/phone/06-render.js':['telefonflate', 'docktest', 'skiptest', 'teleport3d'],
  'src/js/ui/phone/05-rigg-innst-admin.js':['admintest', 'd4dorer', 'docktest', 'worktest', 'geartest'],
  'src/js/ui/phone/04-kvote.js':['quotatest', 'kystvakttest', 'kvfulltest', 'vederlagvarsel'],
  'src/js/ui/phone/03-regler.js':['rulestest', 'sonetest', 'vederlagvarsel'],
  'src/js/ui/phone/02-havn-last-agn-ordre.js':['autolinetest', 'shoptest', 'docktest', 'itemcardtest', 'geartest'],
  'src/js/ui/phone/01-haill-fiske-service.js':['shoptest', 'docktest', 'itemcardtest', 'icestep', 'jobbstripe'], 'tests/jobbstripe.py':['jobbstripe'], 'tests/d4dorer.py':['d4dorer'], 'tests/lasterom.py':['lasterom'],
  'src/js/ui/phone/00-shell.js':['telefonflate', 'docktest', 'teleport3d'],
  'src/js/view3d/25-controls.js':['helmjit', 'teleport3d', 'benchshot', 'profshot', 'f1test', 'trytest'],
  'src/js/view3d/24-cinema.js':['kinotest', 'wetshot', 'benchshot', 'profshot', 'gfxtest', 'hull3d'], 'tests/gfxtest.py':['gfxtest'],
  'src/js/view3d/23-camera-frame.js':['camtest', 'kinotest', 'havshot'],
  'src/js/view3d/22-docks-air.js':['vectest', 'dbg23o', 'kaishot', 'pikseltest'], 'tests/kaishot.py':['kaishot'],
  'src/js/view3d/21-rescue-anchor.js':['anchor3d', 'dbg23o'],
  'src/js/view3d/20-trawl-seine.js':['anchorlight3d', 'tral3d', 'benchshot', 'f1test', 'seabedtest', 'sjobein', 'sprelltest'],
  'src/js/view3d/19-wildlife-npc.js':['dbg23o', 'vectest', 'f1test'],
  'src/js/view3d/18-setup.js':['dbg23o', 'teleport3d', 'ultratest', 'f1test', 'qdowntest', 'seatrytest', 'pikseltest'], 'tests/seatrytest.py':['seatrytest'],
  'src/js/view3d/17-draw.js':['dbg23o', 'ultratest', 'wetshot', 'seabedtest', 'nearedge'], 'tests/seabedtest.py':['seabedtest'], 'tests/nearedge.py':['nearedge'],
  'src/js/view3d/17b-inland-water.js':['dbg23o', 'vectest', 'lighttest'],
  'src/js/view3d/16-motion.js':['trackfollow', 'routetest', 'helmjit', 'wetshot', 'hull3d'], 'tests/hull3d.py':['hull3d'],
  'src/js/view3d/15-env-mooring.js':['moortest', 'skytest', 'wetshot'],
  'src/js/view3d/17c-trees.js':['dbg23o', 'treeshot'], 'src/data/trees.b64':['treeshot'],
  'src/js/view3d/17h-shore.js':['dbg23o', 'havnshot'], 'src/js/view3d/17i-rocks.js':['dbg23o', 'coast3d'], 'tools/map/shore.py':[],
  'src/js/view3d/17g-marina.js':['dbg23o', 'havnshot'], 'src/data/marina.json':['havnshot'],
  'src/js/view3d/17f-near.js':['dbg23o', 'lifeshot'], 'src/data/naer.b64':['lifeshot'],
  'src/js/view3d/17e-life.js':['dbg23o', 'lifeshot'], 'src/data/dyr.b64':['lifeshot'], 'src/data/fuglefjell.json':['lifeshot'],
  'src/js/view3d/17d-vind.js':['dbg23o', 'vindshot'], 'src/data/vind.b64':['vindshot'], 'src/data/vind.json':['vindshot'],
  'src/js/view3d/14-sea.js':['sea3d', 'seatrytest', 'wakeshot', 'driftwake', 'skumkant', 'stromshot', 'brottshot', 'monster'], 'src/js/view3d/14b-fft.js':['dbg23o', 'sea3d', 'fellessjo', 'brottshot', 'monster'], 'tests/monster.py':['monster'], 'tests/brottshot.py':['brottshot'], 'tests/brottaar.py':['brottaar'], 'tests/fellessjo.py':['fellessjo'], 'src/js/core/03k-hav-fft.js':['dbg23o', 'monster'], 'tests/stromshot.py':['stromshot'], 'tests/stromtest.py':['stromtest'], 'tests/skumkant.py':['skumkant'],
  'src/js/view3d/13-instruments.js':['heattest', 'dbg23o', 'wetshot', 'sprelltest'],
  'src/js/view3d/12-skiff.js':['dbg23o', 'deckshot', 'wetshot', 'sprelltest'],
  'src/js/view3d/11-bunker.js':['bunkertest'],
  'src/js/view3d/10-gear.js':['haultest', 'dbg23o', 'sprelltest'],
  'src/js/view3d/09-landing-deck.js':['landtest', 'deckshot', 'workshot', 'sprelltest'], 'tests/sprelltest.py':['sprelltest'],
  'src/js/view3d/08-plants.js':['unittest', 'landtest', 'sjobein', 'lemmer'],
  'src/js/view3d/07-harbour-unit.js':['unittest', 'yardtest', 'signtest', 'sp44shot'],
  'src/js/view3d/06-buildings-lights.js':['vectest', 'lighttest'],
  'src/js/view3d/05-quays-breakwaters.js':['landtest', 'unittest', 'vectest', 'havnshot', 'marktest', 'merkeshot'],
  'src/js/view3d/04-vec-packs.js':['vectest', 'sunshot', 'svalbardtest'], 'tests/sunshot.py':['sunshot'], 'tests/svalbardtest.py':['svalbardtest'],
  'src/js/view3d/03-berths-naust.js':['sitetest', 'unittest', 'kaishot'],
  'src/js/view3d/02-mesh-terrain.js':['kaishot', 'landtest', 'teleport3d', 'dbg23o'],
  'src/js/view3d/01-shaders.js':['skytest', 'sea3d', 'skumkant', 'lighttest', 'dbg23o', 'wetshot', 'f1test', 'gfxtest', 'sunshot', 'monster'],
  'src/js/view3d/00-head.js':['dbg23o', 'teleport3d', 'benchshot', 'profshot', 'f1test', 'qdowntest', 'pikseltest'], 'tests/qdowntest.py':['qdowntest'],
  'supabase/migrations/20261012120000_skippertak.sql':['skiptest'], 'tests/skiptest.py':['skiptest'],
  'src/js/core/09i-look.js':['looktest'], 'src/js/ui/10g-wardrobe.js':['looktest'], 'src/js/ui/05j-catchfeed.js':['uishots'], 'src/js/ui/05k-ordbok.js':['uishots'], 'tools/harbour/garderobe.py':[], 'tools/harbour/garderobe_bilder.py':[], 'tools/harbour/arbeider.py':[], 'tools/harbour/vestarm.py':[], 'tests/unit/sikker.test.mjs':[], 'tests/unit/merker.test.mjs':[], 'src/data/regmerke.json':['regmarktest', 'maletest'], 'tools/regmerke/regmerke.py':[], 'tools/harbour/hender.py':[], 'tests/selfcrew.py':['selfcrew'], 'src/js/core/09f-merker.js':['merketest', 'fartstidtest', 'trip2'], 'src/js/core/09g-turer.js':['autonavtest', 'turtest', 'trip2', 'booktest'], 'src/js/ui/05f-turer.js':['turtest'], 'src/js/core/09h-press.js':['posttest', 'turtest', 'lagtest'], 'src/js/ui/05g-press.js':['posttest'], 'tests/posttest.py':['posttest'], 'supabase/migrations/20261007170000_news.sql':[], 'supabase/migrations/20261007171000_news_get_fix.sql':[], 'supabase/migrations/20261007180000_news_more.sql':[], 'supabase/migrations/20261007190000_news_skrei.sql':[], 'src/data/fyr.json':['turtest'], 'tools/map/fyr.py':[], 'tests/turtest.py':['turtest'], 'src/js/ui/05e-merker.js':['merketest'], 'src/js/core/09m-kystkart.js':['kystkarttest', 'merketest'], 'src/js/ui/05h-kystkart.js':['kystkarttest'], 'tests/kystkarttest.py':['kystkarttest'], 'tests/unit/kystkart.test.mjs':[], 'src/js/core/09n-ukas.js':['uketest'], 'src/js/ui/05i-ukas.js':['uketest'], 'tests/uketest.py':['uketest'], 'tests/unit/ukas.test.mjs':[], 'supabase/migrations/20261103120000_push_ukas.sql':['sqltest'], 'tests/merketest.py':['merketest'], 'src/js/core/09e-fartstid.js':['fartstidtest'], 'tests/fartstidtest.py':['fartstidtest'], 'src/js/ui/10j-paint.js':['maletest', 'regnrtest', 'sponsor2test'], 'tests/maletest.py':['maletest'], 'tests/regnrtest.py':['regnrtest'],
  'src/js/ui/10x-lag.js':['lag2test', 'lag2avt', 'lag2uke', 'lag2kanal', 'lag2coop', 'lag2liga', 'lag2hjelp', 'lag2fadder'], 'tests/lag2hjelp.py':['lag2hjelp'], 'tests/lag2fadder.py':['lag2fadder'], 'supabase/migrations/20261208070000_lag2_help.sql':['sqltest'], 'supabase/migrations/20261214160000_brems_tall2.sql':['sqltest'], 'supabase/migrations/20261215120000_oppslag.sql':['sqltest'],
  # (the admin's handbook card, OV7: the build reads Ordboka and the pages for its titles and words; a page file is covered as 07d-oppslag.js) 'supabase/migrations/20261208080000_lag2_fadder.sql':['sqltest'], 'supabase/migrations/20261210190000_landings_player_id.sql':['sqltest'], 'supabase/migrations/20261208095000_lag2_pos.sql':['sqltest'], 'supabase/migrations/20261208100000_lag2_kvote.sql':['sqltest'], 'tests/lag2liga.py':['lag2liga'], 'supabase/migrations/20261208040000_lag2_liga_ev.sql':['sqltest'], 'supabase/migrations/20261208050000_lag2_rec.sql':['sqltest'], 'tests/lag2coop.py':['lag2coop'], 'supabase/migrations/20261208010000_lag2_coop.sql':['sqltest'], 'supabase/migrations/20261208020000_lag2_hjemmel.sql':['sqltest'], 'supabase/migrations/20261208030000_lag2_liga.sql':['sqltest'], 'supabase/migrations/20261208060000_lag2_rep.sql':['sqltest'], 'tests/lag2test.py':['lag2test'], 'supabase/migrations/20261207200000_lag2.sql':['sqltest'],
  'src/js/core/09r-lag.js':['lag2avt', 'lag2uke', 'lag2liga'], 'tests/lag2avt.py':['lag2avt'], 'tests/lag2uke.py':['lag2uke'], 'tests/lag2kanal.py':['lag2kanal'], 'supabase/migrations/20261208000000_lag2_kanal.sql':['sqltest'], 'supabase/migrations/20261207235000_lag2_uke.sql':['sqltest'], 'supabase/migrations/20261207230000_lag2_avtale.sql':['sqltest'], 'tests/unit/lag.test.mjs':[],
  'src/js/ui/10p-install.js':['installtest', 'maptest'], 'supabase/migrations/20261011120000_sync.sql':['sqltest'], 'supabase/migrations/20261013120000_active.sql':['sqltest', 'synctest'], 'supabase/migrations/20261110170000_shop_gate.sql':['sqltest'], 'supabase/migrations/20261110160000_cheat_flags.sql':['sqltest'], 'supabase/migrations/20261017120000_turokonomi.sql':['sqltest'], 'supabase/migrations/20261013130000_active_age.sql':['sqltest', 'synctest'], 'src/js/ui/10f-cloud.js':['sportest', 'tabtest', 'synctest', 'lagringtest', 'cloudtest', 'errtest', 'guesttest', 'pwatest', 'boottest', 'pushtest', 'starttest', 'bootgtest'], 'supabase/migrations/20261006180000_guest.sql':['sqltest'], 'supabase/migrations/20261007090000_livery.sql':['sqltest'], 'supabase/migrations/20261007100000_designs.sql':['sqltest'], 'supabase/migrations/20261007110000_logos.sql':['sqltest'], 'supabase/migrations/20261007120000_names.sql':['sqltest'], 'supabase/migrations/20261007130000_seen.sql':['sqltest'], 'supabase/migrations/20261008120000_pos_world.sql':['sqltest', 'cloudtest'], 'supabase/migrations/20261103120000_route.sql':['sqltest', 'cloudtest'], 'supabase/migrations/20261007140000_ach.sql':['sqltest'], 'supabase/migrations/20261007150000_funnel.sql':['sqltest'], 'supabase/migrations/20261010100000_tut_steps.sql':['sqltest'], 'supabase/migrations/20261010120000_hb.sql':['sqltest'], 'supabase/migrations/20261027120000_tut_time.sql':['sqltest'], 'tests/tutcoast.py':['tutcoast'], 'src/js/ui/10g-push.js':['skiptest', 'pushtest'], 'src/js/ui/10h-world.js':['cloudtest', 'peergear', 'eventtest', 'rttest', 'pubfolk'], 'tests/rttest.py':['rttest'], 'tools/server/rt/server.mjs':['rttest'], 'tools/server/rt/package.json':['rttest'], 'tools/server/rt/package-lock.json':['rttest'], 'tools/server/vhf/server.mjs':['vhftest'], 'tools/server/vhf/package.json':['vhftest'], 'tools/server/vhf/package-lock.json':['vhftest'], 'tests/vhftest.py':['vhftest'], 'tests/lasttest_vhf.mjs':[], 'tools/server/rt-roll.sh':[], 'tools/server/rt-roll-test.sh':[], 'supabase/migrations/20261208090000_vhf_ticket.sql':['sqltest'], 'supabase/migrations/20261105160000_rt_ticket.sql':['sqltest'], 'src/js/ui/10i-shop.js':['boostklokke', 'skiptest', 'kjoptest', 'guesttest'], 'supabase/migrations/20261006040000_shop.sql':['sqltest'], 'supabase/migrations/20261006120000_feedback_agent.sql':['sqltest'], 'supabase/migrations/20261006140000_feedback_reward.sql':['sqltest'], 'supabase/migrations/20261006160000_device_data.sql':['sqltest'], 'src/data/climate.json':['climtest'], 'tools/climate/fetch.py':[], 'supabase/functions/shop-checkout/index.ts':['kjoptest'], 'supabase/functions/stripe-webhook/index.ts':['sqltest'], 'supabase/functions/account-delete/index.ts':['cloudtest'], 'supabase/migrations/20261011160000_delete_me2.sql':['sqltest'], 'src/data/loader-land.b64':['boottest'], 'src/data/loader-port.b64':['boottest'], 'src/vendor/authkit.js':['cloudtest'], 'src/admin/index.html':['admintest'], 'src/data/cloud.json':['cloudtest', 'admintest'],
  'src/legal/personvern.html':['cloudtest'], 'supabase/migrations/20261005120000_push.sql':['sqltest'], 'src/legal/vilkar.html':['cloudtest'], 'src/legal/kilder.html':['cloudtest'], 'src/legal/kontakt.html':['cloudtest'], 'src/data/font-archivo.b64':['cloudtest'], 'src/data/font-serif.b64':['cloudtest'], 'src/data/font-serif-i.b64':['cloudtest'], 'src/legal/legal.css':['cloudtest'],
  'supabase/migrations/20261004120000_cloud.sql':['sqltest'], 'supabase/migrations/20261005180000_feedback.sql':['sqltest'], 'supabase/migrations/20261105120000_fb_meta.sql':['sqltest'], 'supabase/migrations/20261105130000_guest_world.sql':['sqltest'], 'supabase/migrations/20261105140000_liv_owned.sql':['sqltest'], 'supabase/migrations/20261105150000_rydd.sql':['sqltest'], 'supabase/migrations/20261005200000_save_sync.sql':['sqltest'], 'supabase/migrations/20261006000000_world_v2.sql':['sqltest'], 'supabase/migrations/20261006010000_feedback_media.sql':['sqltest', 'feedbacktest'], 'supabase/migrations/20261006020000_toplist.sql':['sqltest', 'cloudtest'],  'supabase/migrations/20261006030000_push_rules.sql':['sqltest', 'pushtest'], 'supabase/migrations/20261005220000_presence.sql':['sqltest'], 'src/js/ui/06e-feedback.js':['feedbacktest'],
  'src/js/core/00-proj.js':['projtest', 'trip2'], 'src/js/core/01b-mapdata.js':['maptest', 'boottest', 'trip2', 'dbg23o', 'teleport3d'], 'src/data/flyte.json':['vectest'], 'src/js/core/01c-vec.js':['vectest', 'npctest', 'harbourtest', 'trip2', 'vindshot'], 'src/js/core/01d-coast.js':['routetest', 'charttest', 'maptest', 'trip2', 'npctest', 'helmtest', 'harbourtest', 'seatest', 'moortest'], 'tools/mappack.mjs':[], 'build.mjs':['boottest', 'trip2', 'pwatest', 'vectest', 'errtest'], 'src/js/errtrap.js':['errtest', 'cloudtest', 'boottest', 'sportest'], 'tests/sportest.py':['sportest'], 'tests/errtest.py':['errtest'], 'supabase/migrations/20261102150000_err_alert.sql':['sqltest'], 'supabase/migrations/20261213170000_err_alert_rate.sql':['sqltest'], 'supabase/functions/_shared/report.ts':['sqltest'], 'tools/map/deep.py':['bktest'], 'tests/bktest.py':['bktest'], 'tests/walktest.py':['walktest'], 'src/js/deckcrew.js':['crewwalk', 'crewclip', 'jigshot', 'workshot', 'selfcrew', 'sjobein', 'ordredekk'], 'tests/crewclip.py':['crewclip'], 'tools/deck/pause.py':[], 'src/data/deck-pause.b64':['workshot'], 'tests/crewwalk.py':['crewwalk'], 'src/pwa/sw.js':['pwatest'], 'src/pwa/manifest.webmanifest':['pwatest'], 'src/pwa/favicon.svg':['pwatest'], 'src/pwa/icon-192.png':['pwatest'], 'src/pwa/icon-512.png':['pwatest'], 'src/pwa/icon-maskable-512.png':['pwatest'], 'src/pwa/og-image.jpg':[], 'src/pwa/favicon-en.svg':['pwatest', 'spillnavn'], 'src/pwa/icon-en-192.png':['pwatest', 'spillnavn'], 'src/pwa/icon-en-512.png':['pwatest'], 'src/pwa/icon-en-maskable-512.png':['pwatest'], 'src/pwa/og-image-en.jpg':['spillnavn'], 'src/brand/logo.svg':['boottest', 'uketest', 'cloudtest'], 'tools/brand/logo-assets.mjs':[], 'tools/brand/og-photo.jpg':[], 'src/data/map/manifest.json':['trip2', 'maptest', 'harbourtest', 'moortest', 'unittest', 'landtest', 'routetest', 'seatest', 'dbg23o', 'sea3d', 'teleport3d'], 'src/js/core/01-world.js':['trip2', 'harbourtest', 'unittest', 'worldtest', 'draftlooptest', 'legmemotest'], 'tests/draftlooptest.py':['draftlooptest'], 'src/js/core/02-species-gear.js':['autolinetest', 'selltest', 'shoptest', 'vesseltest', 'fuelcal', 'bktest', 'opptest'], 'tests/fuelcal.py':['fuelcal'], 'src/data/boat-tral60.b64':['tral3d', 'vesseltest', 'brotest'], 'src/data/boat-not75.b64':['tral3d', 'brotest'], 'src/data/boat-al45.b64':['tral3d', 'vesseltest', 'brotest', 'h2dshot'], 'src/data/boat-krabbe50.b64':['tral3d', 'vesseltest', 'brotest'], 'src/data/boat-ringnot38.b64':['vessel3d', 'vesseltest', 'brotest', 'lanterntest'], 'src/data/boat-ringnot38-side.b64':['vesseltest'], 'tools/boats/ringnot38.py':['vessel3d'], 'src/data/boat-kyst21.b64':['tral3d', 'vesseltest'], 'src/data/boat-kyst15.b64':['tral3d', 'vesseltest', 'brotest'], 'src/data/boat-hs11.b64':['tral3d', 'vesseltest', 'brotest'], 'src/js/core/03-simulation.js':['autolinetest', 'tutfull', 'skattetest', 'lotttest', 'boktest', 'keeptest', 'heattest', 'decktest', 'simday', 'calib', 'vesseltest', 'fuelcal', 'unittest', 'tidetest', 'climtest', 'bktest', 'yardupgtest'], 'src/data/tide.json':['tidetest', 'unittest'], 'src/js/core/07d-rorbu.js':['rorbutest', 'coast3d'], 'src/js/core/07e-havn.js':['kaishot', 'havntest', 'driftsplan2kyst', 'havnstengt'], 'src/js/core/07f-kar.js':['landtest', 'vesseltest', 'yardupgtest'], 'tests/karshot.py':[], 'tests/karland.py':[], 'tests/landtest.py':['landtest'], 'tests/havntest.py':['havntest'], 'tests/keeptest.py':['keeptest'], 'supabase/migrations/20261023120000_berths.sql':[], 'src/data/rorbuer.json':['rorbutest', 'coast3d', 'placetest'], 'src/data/harbour-rorbu.b64':['coast3d'], 'src/data/harbour-brygge.b64':['vectest'], 'tools/harbour/brygge.py':[],
  'src/js/core/03b-sea.js':['seatest', 'calib', 'simday', 'progweek', 'trip2', 'sea3d'],
  'tests/vederlagtest.py':['vederlagtest'], 'tests/vederlagvarsel.py':['vederlagvarsel'], 'src/js/core/03d-quota.js':['autolinetest', 'quotatest', 'fleet2test', 'selltest', 'progweek', 'bktest'], 'tests/skagtest.py':['skagtest'], 'tests/sor62test.py':['sor62test'], 'src/js/core/03e-rules.js':['skagtest', 'sor62test', 'snokrabbetest', 'autolinetest', 'rulestest', 'sonetest', 'r4test', 'geartest', 'selltest', 'vesseltest', 'trip2', 'bktest'], 'src/data/rules.json':['rulestest', 'sonetest', 'trip2'], 'tools/rules/regler.py':[], 'tools/rules/fetch.py':[], 'tools/rules/look.py':[],
  'src/js/core/03c-stability.js':['stabtest', 'calib', 'simday', 'progweek', 'worktest', 'trip2', 'sea3d', 'hull3d'],
  'src/js/core/04-crew.js':['krabbefabrikktest', 'fabrikktest', 'lotttest', 'skiptest', 'fleet2test', 'opsowntest', 'worktest', 'crewlifetest', 'selfcrew', 'lybtest'], 'src/js/core/05-vessels.js':['tutfull', 'krabbefabrikktest', 'colregtest', 'keeptest', 'autonavtest', 'turtest', 'decktest', 'trip2', 'heattest', 'worktest', 'vectest', 'npctest', 'towtest', 'tattest', 'peergear'], 'src/data/boat-redning.b64':['towtest', 'dbg23o'], 'src/js/core/06-services.js':['posttest', 'turtest', 'fixtest', 'fleet3test', 'opsowntest', 'seasontest'],
  'src/js/core/07-harbours.js':['krabbefabrikktest', 'fabrikktest', 'kotest', 'kaishot', 'naustleia', 'harbourtest', 'landtest', 'bunkertest', 'moortest', 'unittest', 'vectest', 'rorbutest', 'havntest', 'havtur'], 'src/js/core/08-lore.js':['loretest'], 'src/js/core/09-tattoos.js':['tattest'],
  'src/data/deck-mob.b64':['deckshot'], 'tools/deck/mob.py':[], 'tools/boats/glbadd.py':[], 'tools/boats/qa/glbdiff.py':[],
  'src/js/core/06d-plan-felles.js':['skiptest', 'driftsplan2test', 'opsowntest', 'fleet2test', 'geartest', 'skipdrift'], 'src/js/core/06k-plan3.js':['driftsplan3test'], 'tests/driftsplan3test.py':['driftsplan3test'], 'src/js/core/06g-plan2.js':['skipdrift', 'driftsplan2test', 'driftsplan3test', 'havplantest', 'driftsplan2kyst'], 'src/js/core/06h-plan2-engine.js':['planlaas_ui', 'skipdrift', 'driftsplan2test', 'driftsplan3test', 'fleet2test', 'havplantest', 'driftsplan2kyst'], 'tests/driftsplan2test.py':['driftsplan2test', 'driftsplan2kyst'], 'tests/driftsplan2kyst.py':['driftsplan2kyst'], 'tests/planlaas_ui.py':['planlaas_ui'], 'tools/saves/fetch.py':['fetchsaves'], 'tests/fetchsaves.py':['fetchsaves'], 'src/js/ui/05d-plan2.js':['planlaas_ui', 'driftsplan2ui', 'driftsplan2test', 'havplantest', 'driftsplan2kyst'], 'src/js/ui/03g-planmap.js':['driftsplan2map', 'nabobruk'], 'tests/driftsplan2map.py':['driftsplan2map'], 'tests/driftsplan2ui.py':['driftsplan2ui'], 'tests/opsowntest.py':['opsowntest'], 'tests/fleet2test.py':['fleet2test'], 'tests/fleet3test.py':['fleet3test'], 'tests/geartest.py':['geartest'], 'src/js/core/10-gear.js':['haillplass', 'snokrabbetest', 'autolinetest', 'turtest', 'geartest', 'booktest', 'bktest', 'caretest', 'jigalongtest', 'opptest'], 'src/js/core/10b-gearcare.js':['autolinetest', 'geartest', 'caretest', 'docktest', 'seaworktest'], 'tests/seaworktest.py':['seaworktest'], 'src/js/core/11-route.js':['autonavtest', 'routetest', 'obstest'], 'src/js/core/11b-obstacles.js':['obstest', 'routetest'], 'src/js/core/11c-leinett.js':['autonavtest', 'routetest', 'havtur', 'draftlooptest'], 'src/data/leinett.json':['autonavtest', 'routetest'], 'tools/leia/leinett.py':[], 'tools/leia/bake.py':[], 'src/js/core/01e-marks.js':['marktest', 'obstest', 'lighttest'], 'src/js/core/12-heat.js':['heatgeartest', 'heattest', 'heatpick'], 'src/js/core/13-work.js':['worktest', 'decktest', 'opsowntest', 'selfcrew', 'opptest', 'ordredekk'], 'src/js/core/14-crewlife.js':['worktest', 'fleet2test', 'saytest', 'crewlifetest', 'selfcrew', 'opptest'], 'tests/crewlifetest.py':['crewlifetest'], 'src/js/core/15-energy.js':['boostklokke', 'skipdrift', 'skiptest', 'autonavtest', 'worktest', 'trip2', 'sleeptest', 'rorbutest', 'sitetest', 'bunktest', 'havtur'], 'tests/bunktest.py':['bunktest'],
  'src/js/ui/01-i18n.js':[], 'src/js/ui/02-format-state.js':['tabtest', 'timetest', 'mig2test', 'pwatest', 'cashfxtest', 'errtest', 'roetest'], 'src/js/ui/03-map.js':['colregtest', 'driftsplan2map', 'routetest', 'charttest', 'vectest', 'npctest', 'placetest', 'sidetab', 'vindshot', 'etikett', 'legmemotest'], 'src/js/ui/03a-chart.js':['charttest'], 'src/js/ui/03b-route.js':['autonavtest', 'routetest', 'r4test', 'naustleia'],
  'src/js/ui/03c-heat.js':['heatgeartest', 'heattest', 'heatpick', 'vederlagvarsel'], 'src/js/ui/03h-radar.js':['radartest', 'fugletest'], 'src/js/core/12s-fugl.js':['fugletest', 'radartest'], 'tests/fugletest.py':['fugletest'], 'src/data/sule.b64':['fugletest'], 'tools/wild/sule.py':['fugletest'], 'src/data/terne.b64':['fugletest'], 'tools/wild/terne.py':['fugletest'], 'src/js/core/12r-radar.js':['radartest'], 'tests/radartest.py':['radartest'], 'src/js/ui/03e-miniplot.js':['teleport3d', 'tut', 'colregtest'], 'src/js/ui/03f-search.js':['searchtest'], 'src/js/ui/10k-friends.js':['friendtest', 'nabobruk'], 'src/js/ui/10l-share.js':['sharetest'], 'src/js/ui/10m-guestbook.js':['gbtest'], 'src/js/ui/10n-hail.js':['hailtest'], 'src/js/ui/10o-ptow.js':['ptowtest'], 'tests/ptowtest.py':['ptowtest'], 'supabase/migrations/20261009260000_tows.sql':['sqltest'], 'tests/hailtest.py':['hailtest'], 'supabase/migrations/20261009240000_hails.sql':['sqltest'], 'tests/gbtest.py':['gbtest'], 'supabase/migrations/20261009220000_guestbook.sql':['sqltest'], 'tests/sharetest.py':['sharetest'], 'supabase/migrations/20261009200000_shared_marks.sql':['sqltest'], 'tests/friendtest.py':['friendtest'], 'tests/kotest.py':['kotest'], 'supabase/migrations/20261107120000_landing_q.sql':['sqltest'], 'supabase/migrations/20261009180000_friends.sql':['sqltest'], 'src/js/ui/03d-setmode.js':['docktest', 'nabobruk'], 'src/js/ui/04-panels-instruments.js':['heattest', 'hudtest', 'colregtest', 'legmemotest'],
  '.claude/settings.json':['hooktest'], '.claude/hooks/okt-start.sh':['hooktest'], '.claude/hooks/lesevakt.py':['hooktest'], '.claude/hooks/commitvakt.py':['hooktest'], '.githooks/pre-push':['hooktest'],
  'src/js/ui/05-tattoo-art.js':['tattest'], 'src/js/ui/05b-work.js':['worktest', 'sleeptest', 'havtur', 'mannskapsordre'], 'tests/mannskapsordre.py':['mannskapsordre'], 'tests/ordredekk.py':['ordredekk'], 'src/js/ui/06-logbook.js':['booktest'], 'src/js/ui/06b-book-tabs.js':['booktest'],
  'src/js/ui/07-guide.js':['vederlagtest', 'tutfull', 'shoptest', 'selltest', 'r4test', 'cashfxtest', 'havtur'], 'src/js/ui/07c-handbook.js':['hbtest', 'itemcardtest'], 'src/js/ui/08b-letter.js':['tut'], 'src/data/letter-env-front.b64':['tut'], 'src/data/letter-env-pocket.b64':['tut'], 'src/data/letter-env-inside.b64':['tut'], 'src/data/letter-env-flap.b64':['tut'], 'src/data/letter-paper.b64':['tut'], 'src/data/font-caveat.b64':['tut'], 'src/data/font-rocksalt.b64':['tut'], 'src/js/ui/08-actions.js':['rutestopp', 'vederlagtest', 'autolinetest', 'lotttest', 'boktest', 'slidertest', 'keeptest', 'cashfxtest', 'sidetab', 'turtest', 'fartstidtest', 'trip2', 'trackfollow', 'r4test', 'docktest', 'booktest', 'shoptest', 'boottest', 'kinotest', 'worldtest'],
  'src/js/ui/09-hand-fishing.js':['hailltest', 'fixtest', 'pubtest'], 'src/js/ui/09b-pub.js':['pubtest', 'pubfolk', 'pubfolk2', 'pokertest'], 'src/js/ui/09d-poker.js':['pokertest', 'pubtest'], 'src/js/core/09q-poker.js':['pokertest'], 'tests/pokertest.py':['pokertest'], 'tests/pubfolk.py':['pubfolk'], 'tests/pubfolk2.py':['pubfolk2'], 'supabase/migrations/20261203100000_pub_chat.sql':['sqltest'], 'supabase/migrations/20261204100000_poker_ledger.sql':['sqltest', 'pokertest'], 'src/js/ui/09c-naust3d.js':['naust3dtest'], 'src/data/naustinne.b64':['naust3dtest'], 'src/js/ui/09c-pubsoc.js':['pubtest', 'lagtest', 'pubfolk'], 'supabase/migrations/20261030160000_lag_board.sql':[], 'supabase/migrations/20261030170000_bygde.sql':[], 'src/data/pub.b64':['pubtest', 'pubfolk2'], 'src/js/ui/10-rod-acts.js':['docktest', 'tut'], 'src/js/ui/10-gear-ui.js':['autolinetest', 'geartest', 'docktest', 'peergear', 'nabobruk'], 'src/js/core/10h-nabobruk.js':['nabobruk'], 'tests/nabobruk.py':['nabobruk'],
  'src/js/core/06e-anchor.js':['anchortest', 'anchorswing', 'bunktest', 'tidetest', 'stromtest'], 'src/data/strom.json':['tidetest', 'anchortest'], 'tools/strom/strom.py':[], 'tests/jukseboot.py':['jukseboot'], 'tests/tidetest.py':['tidetest'], 'tests/anchortest.py':['anchortest'], 'tools/deck/anker.py':['anchor3d'], 'src/data/deck-anchor.b64':['anchor3d'],
  'tests/rutestopp.py':['rutestopp'], 'tests/trytest.py':['trytest'], 'tests/havnstengt.py':['havnstengt'], 'tests/planhjem.py':['planhjem'], 'tests/telefonflate.py':['telefonflate'], 'tests/sjobein.py':['sjobein'], 'tests/lemmer.py':['lemmer'], 'src/data/port-regions.json':['admintest'], 'tests/markettest.py':['markettest'], 'tests/autolinetest.py':['autolinetest'], 'tests/snokrabbetest.py':['snokrabbetest'], 'src/js/core/10d-snokrabbe.js':['krabbefabrikktest', 'haillplass', 'snokrabbetest', 'geartest'], 'tests/unit/autoline.test.mjs':['autolinetest'], 'tests/fabrikktest.py':['fabrikktest'], 'tests/unit/fabrikk.test.mjs':['fabrikktest'], 'tests/havplantest.py':['havplantest'], 'tests/unit/havplan.test.mjs':['havplantest'], 'tests/sponsortest.py':['sponsortest'], 'tests/sponsor2test.py':['sponsor2test'], 'tests/signtest.py':['signtest'], 'tests/signcoast.py':['signcoast'], 'supabase/migrations/20261102140000_sp_report.sql':['sqltest'], 'supabase/migrations/20261108231000_sp_view_iab.sql':['sqltest'], 'supabase/migrations/20261110150000_reg_gift.sql':['sqltest'], 'src/js/core/09l-sponsor.js':['sponsortest', 'sponsor2test'], 'src/js/ui/10r-sponsor.js':['sponsortest', 'signtest', 'sponsor2test'], 'tests/sp44shot.py':['sp44shot'], 'supabase/migrations/20261102130000_sponsors.sql':['sqltest'], 'src/js/core/09k-market.js':['markettest', 'megletest', 'fleet2test', 'kvotemarkedtest'], 'src/js/ui/10q-buymoment.js':['markettest', 'megletest'], 'src/js/ui/phone/13c-megler.js':['markettest', 'megletest', 'sponsor2test', 'kvotemarkedtest'], 'src/js/ui/10s-broker.js':['megletest', 'kvotemarkedtest'], 'tests/megletest.py':['megletest'], 'supabase/migrations/20261107140000_broker.sql':['sqltest'], 'supabase/migrations/20261107160000_funnel_tier.sql':['sqltest'], 'src/js/ui/10c-dock.js':['trytest', 'docktest', 'geartest', 'rorbutest', 'bunktest', 'dockrow', 'roetest'], 'tests/dockrow.py':['dockrow'], 'tests/roetest.py':['roetest'], 'tests/hudtest.py':['hudtest'], 'tests/_env.py':['roetest', 'trip2'], 'tests/tut.py':['tut'], 'src/js/ui/10d-helm.js':['helmtest', 'kontrolltest', 'vhfui'], 'src/js/ui/10z-kontroll.js':['kontrolltest'], 'tests/kontrolltest.py':['kontrolltest'], 'src/js/ui/10e-sound.js':['soundtest', 'cashfxtest'], 'src/js/core/16-helm.js':['helmtest', 'kontrolltest', 'naustleia', 'trip2', 'rorbutest', 'worldtest', 'dyntest'], 'src/js/core/16b-dyn.js':['colregtest', 'dyntest', 'helmtest', 'trackfollow', 'trip2', 'autonavtest'], 'src/js/core/16e-anvtreff.js': ['anvtreff', 'trip2', 'autonavtest', 'cloudtest'], 'src/js/core/16c-hull.js':['hulltest', 'dyntest', 'towtest', 'trip2'], 'tests/hulltest.py':['hulltest'], 'tests/skytest.py':['skytest'], 'tests/skoddeshot.py':['skoddeshot'], 'tests/dyntest.py':['dyntest'], 'src/js/ui/11-boot.js':['fangstboot', 'jukseboot', 'savestest', 'trip2', 'boottest', 'worldtest', 'errtest', 'bootgtest', 'havnstengt', 'planhjem'], 'src/data/haul-garn.b64':['haultest'], 'src/data/gear-marks.b64':['haultest', 'dbg23o'], 'src/data/gear-pot.b64':['potshot'], 'src/data/gear-jig.b64':['jigshot', 'vesseltest'], 'tools/gear/juksamaskin.py':['jigshot'], 'tests/jigshot.py':['jigshot'], 'tools/gear/teine.py':['potshot'], 'tools/boats/potplaces.py':['potshot'], 'tools/boats/potplaces.json':['potshot'], 'src/js/core/05c-air.js':['airtest', 'dbg23o'], 'src/data/air.b64':['airtest', 'dbg23o'], 'src/data/fish.b64':['vesseltest', 'dbg23o'], 'src/data/haul-line.b64':['haultest'], 'src/data/gear-autoline.b64':['h2dshot'], 'tools/gear/autoline.py':['h2dshot'], 'src/data/deck-pall.b64':['h2dshot'], 'tools/deck/pall.py':['h2dshot'], 'tools/boats/al45.py':['h2dshot', 'tral3d'], 'tests/h2dshot.py':['h2dshot'], 'src/js/vessel3d.js':['vessel3d', 'dbg23o', 'vesseltest', 'walktest', 'crewclip', 'lanterntest', 'maletest', 'regmarktest'], 'tests/lanterntest.py':['lanterntest'], 'tests/f1test.py':['f1test'], 'tests/profshot.py':['profshot'], 'tests/boktest.py':['boktest'], 'tests/lotttest.py':['lotttest'], 'tests/skattetest.py':['skattetest'], 'tests/anchorlight3d.py':['anchorlight3d'], 'src/data/boat-malo36.b64':['vessel3d', 'vesseltest'], 'src/data/boat-havsjark35.b64':['vessel3d', 'vesseltest'], 'src/data/boat-havsjark35-side.b64':['vesseltest'], 'src/data/boat-skiff59.b64':['vessel3d', 'vesseltest', 'camtest', 'moortest', 'brotest', 'lanterntest'], 'tools/boats/skiff59.py':['vessel3d', 'brotest', 'lanterntest'], 'src/data/boat-skiff59-side.b64':['vesseltest'], 'src/data/boat-snekke23.b64':['vessel3d', 'vesseltest', 'tut'], 'src/data/boat-snekke26.b64':['vessel3d', 'vesseltest', 'jigshot'], 'src/data/boat-plast31.b64':['vessel3d', 'vesseltest', 'walktest', 'brotest', 'lanterntest', 'regmarktest', 'maletest'], 'src/data/boat-plast31-side.b64':['vesseltest'], 'tools/boats/plast31.py':['vessel3d', 'brotest', 'lanterntest'], 'tests/p31shot.py':[], 'src/data/boat-hurtig11.b64':['vessel3d', 'vesseltest', 'jigshot'], 'src/data/boat-hurtig11-side.b64':['vesseltest'], 'tools/boats/hurtig11.py':['vessel3d'], 'src/data/boat-snekke26-side.b64':['vesseltest'], 'tools/boats/snekke26.py':['vessel3d'], 'tools/boats/snekke23.py':['vessel3d', 'brotest', 'lanterntest'], 'src/data/boat-snekke23-side.b64':['vesseltest'], 'src/data/boat-malo36-side.b64':['vesseltest'], 'src/data/worker.b64':['vessel3d', 'camtest', 'landtest', 'dbg23o', 'looktest', 'unittest', 'workshot', 'deckshot'], 'src/data/folk2.b64':[], 'src/data/harbour-unit.b64':['unittest', 'landtest', 'bunkertest', 'moortest'], 'src/data/harbour-unit-y.b64':['yardtest', 'signcoast'], 'src/data/harbour-unit-s.b64':['stedertest', 'signcoast'], 'tools/harbour/steder.py':['yardtest'], 'tests/yardtest.py':['yardtest'], 'src/styles.css':['kontrolltest', 'telefonflate', 'docktest', 'uishots', 'navbarshot', 'dockrow', 'roetest', 'hudtest'], 'tests/navbarshot.py':['navbarshot'], 'tests/tabtest.py':['tabtest'], 'src/js/core/06b-coastports.js':['starttest', 'trip2', 'seasontest', 'coast3d', 'havtur'], 'src/js/core/06c-steder.js':['stedertest', 'starttest', 'docktest'], 'src/data/steder.json':['stedertest', 'placetest', 'lybtest'], 'tools/steder/svalbard.py':['lybtest'], 'tests/lybtest.py':['lybtest'], 'tests/havtur.py':['havtur'], 'tests/havshot.py':['havshot'], 'src/js/ui/08c-start.js':['starttest', 'tut'], 'src/js/core/09b-records.js':['rectest', 'uketest', 'trip2'], 'src/js/ui/06c-notebook.js':['rectest'], 'src/js/core/09c-seasons.js':['seasontest', 'trip2', 'eventtest'], 'tests/eventtest.py':['eventtest'], 'supabase/migrations/20261030130000_season_ev.sql':[], 'src/js/core/09d-folk.js':['seasontest', 'trip2', 'plantsaytest'], 'src/js/ui/06d-season-folk.js':['uketest', 'seasontest', 'eventtest', 'lagtest'], 'tests/lagtest.py':['lagtest'], 'src/js/core/09j-kystvakt.js':['kystvakttest', 'trip2'], 'tests/kystvakttest.py':['kystvakttest'], 'tools/boats/kv.py':['kystvakttest', 'anchorlight3d'], 'src/data/boat-kv47.b64':['kystvakttest', 'anchorlight3d'], 'src/data/boat-kv90.b64':['kystvakttest', 'anchorlight3d'], 'tests/kvshot.py':[], 'tests/unit/kvskip.test.mjs':['kystvakttest'], 'supabase/migrations/20261030140000_lag_goal.sql':[], 'supabase/migrations/20261030150000_news_kv.sql':[], 'src/js/ui/06f-fishguide.js':['guidetest'], 'src/js/core/07c-naust.js':['sitetest'], 'src/data/harbour-naust.b64':['sitetest'], 'src/data/harbour-shop.b64':['sitetest', 'signtest'], 'src/data/mottak.json':['starttest'], 'src/data/fiske.json':['simday', 'calib', 'kvtest', 'bktest'], 'src/data/fiske-arter.json':[], 'tests/sormaal.py':[], 'tools/npc/fiske.py':[], 'src/js/core/03f-fiske.js':['simday', 'calib', 'kvtest', 'bktest', 'heattest'], 'supabase/migrations/20261102120000_register.sql':['sqltest', 'cloudtest'], 'supabase/migrations/20261103180000_havkonsesjon.sql':['sqltest'], 'src/js/core/03h-is.js':['istest', 'routetest'], 'src/data/is.json':['istest'], 'tools/is/is.py':[], 'tests/istest.py':['istest'], 'tools/tide/eot.py':[], 'src/js/core/03g-trykk.js':['simday', 'calib', 'progweek', 'quotatest', 'kvtest', 'geartest', 'heattest'], 'src/data/felt.json':['charttest', 'marktest', 'simday', 'heattest'], 'src/data/felt-s.b64':['boottest'], 'tools/npc/felt.py':['charttest', 'marktest'], 'tests/unit/felt.test.mjs':[], 'tests/unit/havn.test.mjs':[], 'tests/havnmaal.py':[], 'src/js/core/03j-felt.js':['simday', 'calib', 'kvtest', 'geartest', 'bktest', 'heattest', 'jigalongtest', 'progweek'], 'tests/fiskeplay.py':[], 'src/js/ui/07b-first-trip.js':['tut', 'starttest', 'tutdrift', 'tutfull'], 'tests/tutfull.py':['tutfull'], 'src/index.html':['trip2', 'docktest'], 'tests/deckshot.py':['deckshot'], 'tests/brotest.py':['brotest'], 'tools/deck/fisk.py':['deckshot'], 'tools/deck/rigg.py':['deckshot'], 'tools/deck/kran.py':['deckshot'], 'tools/deck/sikker.py':['deckshot'], 'src/data/deck-fish.b64':['deckshot', 'jigshot', 'decktest'], 'src/data/deck-rig.b64':['deckshot', 'haultest'], 'src/data/deck-crane.b64':['deckshot'], 'src/data/deck-safety.b64':['deckshot'], 'supabase/migrations/20261102130000_gear_owner.sql':['sqltest', 'peergear'], 'tools/npc/senja.py':[], 'src/js/core/05d-hav.js':['havflaate', 'npctest', 'colregtest'], 'src/js/core/05e-sjovei.js':['colregtest', 'npctest', 'autonavtest', 'hudtest', 'havflaate'], 'tests/colregtest.py':['colregtest'], 'tests/unit/sjovei.test.mjs':['colregtest'], 'src/data/havflaate.json':['havflaate'], 'tools/npc/havflaate.py':[], 'tests/havflaate.py':['havflaate'], 'tests/etikett.py':['etikett'], 'src/data/flaate.json':['npctest', 'havntest'], 'tools/npc/flaate.py':[], 'src/js/core/06i-plan2-sno.js':['havplantest', 'driftsplan2test'], 'src/js/core/10e-krabbefabrikk.js':['krabbefabrikktest', 'snokrabbetest'], 'tests/krabbefabrikktest.py':['krabbefabrikktest'], 'tests/unit/krabbefabrikk.test.mjs':['krabbefabrikktest']}
# Ø11.3 (07.11.2026): the collisions are in core/05e-sjovei.js (hulltest 7); and the lanterns' and the anchor light's tests for the file
# Ø11.2 changed (backloggen «lanterntest og anchorlight3d står ikke i COVER»). On a line of their own: the line above is H3b's as well
# TP1 (steg 108): the other players' flags and the shared models
for _f in ('src/js/view3d/13-instruments.js', 'src/js/view3d/20-trawl-seine.js', 'src/js/vessel3d.js', 'tests/flaggshot.py'):
    COVER[_f] = COVER.get(_f, []) + ['flaggshot']
# the admin page in parts (09.12.2026): every file under src/admin/ is admintest's, not trip2's
for _d, _, _fs in os.walk(os.path.join(ROOT, 'src', 'admin')):
    for _n in _fs:
        COVER[os.path.relpath(os.path.join(_d, _n), ROOT).replace(os.sep, '/')] = ['admintest']
COVER['src/js/core/05e-sjovei.js'] = COVER['src/js/core/05e-sjovei.js'] + ['hulltest', 'lanterntest', 'anchorlight3d']
COVER['src/js/core/05e-sjovei.js'] += ['radartest']   # (steg 181: 19 e, the reach and the safe speed with a radar)
COVER['src/js/core/05f-kjolvann.js'] = ['wakeshot', 'sea3d', 'driftwake']   # (#461: the wake's profile, unit test kjolvannprofil.test.mjs)
COVER['tests/egnsei.py'] = ['egnsei']; COVER['tests/salgskatt.py'] = ['salgskatt']; COVER['src/js/ui/08-actions.js'] = COVER.get('src/js/ui/08-actions.js', []) + ['salgskatt', 'rutestopp']; COVER['src/js/ui/07-guide.js'] = COVER.get('src/js/ui/07-guide.js', []) + ['salgskatt']; COVER['tests/radarforklaring.py'] = ['radarforklaring']; COVER['src/js/ui/03h-radar.js'] = COVER['src/js/ui/03h-radar.js'] + ['radarforklaring']; COVER['tests/esctest.py'] = ['esctest']; COVER['src/js/ui/08-actions.js'] = COVER.get('src/js/ui/08-actions.js', []) + ['esctest']; COVER['tests/bifangstord.py'] = ['bifangstord']; COVER['tests/flatefangst.py'] = ['flatefangst']; COVER['src/js/ui/05j-catchfeed.js'] = COVER['src/js/ui/05j-catchfeed.js'] + ['flatefangst']   # (Discord 12.12.2026: the fleet's catch in 3D and on the cards)
COVER['tests/omstart.py'] = ['omstart']; COVER['src/js/ui/08-actions.js'].append('omstart')   # «Start på nytt» goes the new game's way (14.12.2026)
COVER['tests/driftwake.py'] = ['driftwake']   # (the water a slow hull leaves, and the wake off a route, 10.12.2026)
LITE += ['engelsk10']; DRAWS3D.add('engelsk10'); LONG['engelsk10'] = 3600; COVER['tests/engelsk10.py'] = ['engelsk10']   # the first ten minutes in English, no Norwegian word (The Cold Blue, steg 234)
COVER['tests/gl1test.py'] = ['gl1test']
COVER['tests/fdownadm.py'] = ['fdownadm']; COVER['src/js/ui/03-map.js'] = COVER['src/js/ui/03-map.js'] + ['fdownadm']; COVER['src/js/ui/06f-fishguide.js'] = COVER.get('src/js/ui/06f-fishguide.js', []) + ['fdownadm']; COVER['src/js/ui/phone/14-act.js'] = COVER.get('src/js/ui/phone/14-act.js', []) + ['fdownadm']; COVER['src/js/ui/phone/05-rigg-innst-admin.js'] = COVER.get('src/js/ui/phone/05-rigg-innst-admin.js', []) + ['fdownadm']   # (the Admin app's switch for the fished-down sea, 14.12.2026)
COVER['src/js/ui/10y-vhf-audio.js'] = ['vhfaudio']; COVER['tests/vhfaudio.py'] = ['vhfaudio']
COVER['src/js/ui/10e-sound.js'] = COVER.get('src/js/ui/10e-sound.js', []) + ['vhfaudio']   # (SND.ac, steg 207)
# the radio in the game (steg 209, VHF3): the panel, the PTT, the relay (a stand-in and the real one on this machine), the dashboard's VHF,
# the handbook's tip and the patch notes behind #vhf
LITE += ['vhfui']
COVER['src/js/ui/10y-vhf.js'] = ['vhfui']; COVER['tests/vhfui.py'] = ['vhfui']; COVER['supabase/migrations/20261208160000_vhf_alder.sql'] = ['sqltest']
COVER['src/js/ui/10y-vhf-audio.js'] = COVER['src/js/ui/10y-vhf-audio.js'] + ['vhfui']; COVER['tools/server/vhf/server.mjs'] = COVER.get('tools/server/vhf/server.mjs', []) + ['vhfui']
LITE += ['meldtapt']; COVER['tests/meldtapt.py'] = ['meldtapt']   # (D4-1b no. 3: asked before gear still adrift is reported lost)
LITE += ['vhfhakk']; COVER['tests/vhfhakk.py'] = ['vhfhakk']; COVER['src/js/ui/10y-vhf-audio.js'] = list(dict.fromkeys(COVER.get('src/js/ui/10y-vhf-audio.js', []) + ['vhfhakk']))   # (tilbakemelding #1746: the voice whole while the page is busy)
for _f in ('src/js/view3d/13-instruments.js', 'src/js/ui/07c-handbook.js', 'src/js/ui/phone/07-patch.js', 'src/styles.css'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['vhfui']))
for _f in ('src/js/view3d/18-setup.js', 'src/js/view3d/25-controls.js', 'src/js/ui/phone/05-rigg-innst-admin.js', 'src/js/ui/phone/14-act.js'):
    COVER[_f] = COVER.get(_f, []) + ['gl1test']
for _f in ('src/js/ui/phone/14-act.js', 'src/js/ui/phone/12-utstyr-redskap.js'): COVER[_f] = COVER.get(_f, []) + ['meldtapt']
# the item cards' painted pictures (13.11.2026): the atlas and the script that cuts it
COVER['src/data/items.b64'] = ['itemcardtest']; COVER['src/data/tat.b64'] = ['tattest']; COVER['tools/ui/tatoveringer.py'] = ['tattest']; COVER['tools/ui/butikkbilder.py'] = ['itemcardtest']
# H3d1 (07.11.2026): the snow crab vessel rebuilt (krabbe50.py), her gear (snoteine.py), the snow crab and its clusters (fisk.py), the
# cartons of clusters and the live crab's tub (pall.py); h3dshot looks at them in the game (3D, alone)
for _f, _t in (('src/data/boat-krabbe50.b64', ['h3dshot', 'vessel3d', 'lanterntest', 'regmarktest', 'maletest', 'walktest']), ('tools/boats/krabbe50.py', ['h3dshot', 'brotest', 'lanterntest']),
               ('src/data/boat-krabbe50-side.b64', ['vesseltest']), ('tools/gear/snoteine.py', ['h3dshot']), ('src/data/gear-snoteine.b64', ['h3dshot', 'potshot']), ('tools/gear/vinde.py', ['jigshot']), ('src/data/gear-vinde.b64', ['jigshot', 'vesseltest']),
               ('tests/h3dshot.py', ['h3dshot']), ('tools/fish/fisk.py', ['h3dshot']), ('src/data/fish.b64', ['h3dshot']), ('src/data/deck-pall.b64', ['h3dshot']), ('tools/deck/pall.py', ['h3dshot']),
               ('src/js/view3d/10-gear.js', ['h3dshot', 'potshot']), ('src/js/view3d/09-landing-deck.js', ['h3dshot']), ('src/js/view3d/12-skiff.js', ['h3dshot'])):
    COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + _t))
# Ø11.6 (07.11.2026): man overboard. mobtest plays it without 3D (the fall in the game's minute, the mark, the Williamson turn, the ladder,
# the rescue, the near miss); mobshot draws the person in the water, the lifebuoy with its smoke and the rescue boat on its davit (3D,
# alone). On lines of their own, so a merge with the sessions that add to the lists above does not meet them
LITE += ['mobtest']
# steg 16 R (09.11.2026): round or gutted per boat, the switch and the landing note
LITE += ['rundshot']
COVER['tests/rundshot.py'] = ['rundshot']
COVER['src/js/core/06j-hopp.js'] = ['hopptest']; COVER['tests/hopptest.py'] = ['hopptest']
LITE += ['kapplop']   # kappløpet Lindesnes–Nordkapp, kjernen (KL1, steg 116a); trenger hele kysten i bygget
# (07.12.2026) the way out of a harbour through narrow water, sailed by a driftsplan with the boat model: Flatanger mottak, three boats
# (tests/trangut.py, eight minutes or so; needs the whole coast in the build)
LITE += ['trangut']; LONG['trangut'] = 1500; COVER['tests/trangut.py'] = ['trangut']; COVER['src/js/core/16b-dyn.js'] = COVER.get('src/js/core/16b-dyn.js', []) + ['trangut']
COVER['src/js/core/09o-kapplop.js'] = ['kapplop', 'hopptest']; COVER['src/js/core/11-route.js'] = COVER.get('src/js/core/11-route.js', []) + ['kapplop']; COVER['tests/kapplop.py'] = ['kapplop']; COVER['tests/unit/kapplop.test.mjs'] = []
D3 += ['kapplopshot']   # kappløpet på skjermen i begge formater (KL2, steg 117): fanen, løypa i kartet, klokka, oppgavene fra skjermen; trenger hele kysten
LONG['kapplopshot'] = 3000   # (KL3 la tavla til i begge formater, rundt tre minutter hver: 2 057 s før)
COVER['src/js/ui/05l-kapplop.js'] = ['kapplopshot']; COVER['tests/kapplopshot.py'] = ['kapplopshot']
for _f in ('src/js/ui/05f-turer.js', 'src/js/ui/phone/02-havn-last-agn-ordre.js', 'src/js/ui/03e-miniplot.js', 'src/js/ui/04-panels-instruments.js', 'src/js/ui/06d-season-folk.js', 'src/js/ui/03-map.js', 'src/js/ui/08-actions.js', 'src/js/ui/phone/14-act.js'): COVER.setdefault(_f, []).append('kapplopshot')
COVER['src/js/ui/10u-hopp.js'] = ['hopptest', 'hoppshot', 'fasittest']; COVER['src/js/ui/10v-profil.js'] = ['profiltest']; COVER['supabase/migrations/20261116120000_lansering.sql'] = ['sqltest']; COVER['supabase/migrations/20261116210000_profil_ferdigheter.sql'] = ['sqltest', 'profiltest'];  COVER['supabase/migrations/20261116180000_prisstige.sql'] = ['sqltest', 'skiptest']; COVER['tests/profiltest.py'] = ['profiltest']; COVER['supabase/migrations/20261112200000_hopp.sql'] = ['sqltest', 'fasittest']; COVER['tests/hoppshot.py'] = ['hoppshot']; COVER['src/js/core/06j-hopp.js'] += ['hoppshot']
D3 += ['hoppshot']   # spoleknappen, kortet og hoppet i 3D i begge formater (HO2, steg 105)
LONG['hoppshot'] = 2400   # (both formats, and the first frames after a hop draw every pack round the stop: minutes in SwiftShader; out on time at 900 s 12.11.2026)
for _f in ('src/js/ui/07-guide.js', 'src/js/ui/08-actions.js', 'src/js/ui/05d-plan2.js'): COVER.setdefault(_f, []).append('rundshot')
D3 += ['mobshot']
COVER['src/js/core/14b-sikkerhet.js'] = ['mobtest', 'seaworktest']
# Ø8b M (08.11.2026): the meals, the cook and where to rest, on screen in both formats
for _f in ('src/js/core/14-crewlife.js', 'src/js/core/15-energy.js', 'src/js/ui/05b-work.js', 'src/js/core/13-work.js'): COVER[_f] = COVER.get(_f, []) + ['mannskapshot']
COVER['tests/mannskapshot.py'] = ['mannskapshot']; COVER['tests/unit/mannskap.test.mjs'] = []   # (crewtest is run by hand: it is in no list)
COVER['src/js/ui/10s-mob.js'] = ['mobtest', 'mobshot']
COVER['tests/mobtest.py'] = ['mobtest']
COVER['tests/mobshot.py'] = ['mobshot']
# Out from the quay with Autonav (08.11.2026): Father's naust with a way out by water (core/07c-naust.js naustWay, ui/03b-route.js leiaTo)
# and the sealed harbours' legs over their own fill (core/07-harbours.js quayLandLeg, read by core/01-world.js legClearMemo). utfrakai
# needs the whole coast in the build. On lines of their own, as above
LITE += ['utfrakai']
VECB += ['utfrakai']
COVER['tests/utfrakai.py'] = ['utfrakai']
for _f in ('src/js/core/07c-naust.js', 'src/js/ui/03b-route.js', 'src/js/core/07-harbours.js', 'src/js/core/01-world.js'):
    COVER[_f] = COVER.get(_f, []) + ['utfrakai']
# No harbour shut in by its own quay and fill (13.11.2026; tools/steder/lukkflytt.py): every harbour along the coast has a way in over
# water. Needs the whole coast in the build. On lines of their own, as above
COVER['supabase/migrations/20261117160000_agent_incidents.sql'] = ['sqltest']
LITE += ['lukket']
VECB += ['lukket']
COVER['tests/lukket.py'] = ['lukket']; COVER['tools/steder/lukkflytt.py'] = ['lukket']
for _f in ('src/data/mottak.json', 'src/data/steder.json', 'src/js/core/06b-coastports.js', 'src/js/core/06c-steder.js', 'src/js/core/07-harbours.js'):
    COVER[_f] = COVER.get(_f, []) + ['lukket']
# The ground at the harbour units' walls (13.11.2026, Engenes verft: «utgravninger og tagger»): pictures from the land, near and straight down,
# and the ground along the back and the sides (G3._debug.unitEdge). 3D, needs dist-vec. On lines of their own, as above
D3 += ['enhetshot']
VECB += ['enhetshot']
COVER['tests/enhetshot.py'] = ['enhetshot']
COVER['src/js/view3d/03-berths-naust.js'] = COVER.get('src/js/view3d/03-berths-naust.js', []) + ['enhetshot']
# Every place a boat can lie, with the older coastal vessel (13.11.2026; tests/allesteder.py, around 80 minutes for the harbours, the
# rorbuer and the naust, a few hours with the coast's harbours): only for the rorbuer's and the naust's places and the test itself; the
# whole regression runs it. Needs the whole coast. On lines of their own, as above
LITE += ['allesteder']
D3 += ['as1valga']; VECB.append('as1valga'); COVER['tests/as1valga.py'] = ['as1valga']   # (steg 126 Valg A: the boat inside the pile quay at the naust and the rorbuer, 3D; needs the whole coast)
VECB += ['allesteder']
COVER['tests/allesteder.py'] = ['allesteder']
for _f in ('src/js/core/07c-naust.js', 'src/js/core/07d-rorbu.js'):
    COVER[_f] = COVER.get(_f, []) + ['allesteder']
for _f, _t in (('src/js/view3d/21-rescue-anchor.js', 'mobshot'), ('src/js/deckcrew.js', 'mobshot'), ('src/js/deckcrew.js', 'lemmer'), ('src/js/core/04-crew.js', 'mobtest'), ('src/js/core/13-work.js', 'mobtest'), ('src/js/core/05-vessels.js', 'mobtest'), ('src/js/ui/03-map.js', 'mobtest'), ('src/js/ui/10e-sound.js', 'mobtest')):
    COVER[_f] = COVER.get(_f, []) + [_t]
# Kvotemarkedet, the core (KM1, 08.11.2026): pure functions tested in tests/unit/kvotemarked.test.mjs (run first by changed); in the game only
# the free right's two years at the new year (quotaNewYear) and the cap in Kvote → Marked, which quotatest sees. On lines of their own
COVER['src/js/core/03i-kvotemarked.js'] = ['quotatest', 'kvotemarkedtest']
# Handlingsrommet (steg 149, K1): the layer the screen asks, and landConf, which sell() and the quay's warning use
COVER['src/js/core/03l-room.js'] = ['quotatest', 'r4test', 'selltest']
COVER['tests/unit/room.test.mjs'] = []
# the quota meter and the warnings (steg 150, K2)
COVER['src/js/core/03l-room.js'] += ['kvotemaal']
COVER['tests/kvotemaal.py'] = ['kvotemaal']
# the purchase card (steg 151, K3): it promises what the purchase does
COVER['src/js/core/03l-room.js'] += ['romtest']
COVER['src/js/core/03l-room.js'] += ['vederlagtest']   # (steg 161: confPay, confTi)
COVER['tests/romtest.py'] = ['romtest']
# the stages and the words (steg 152, K4)
COVER['tests/trinntest.py'] = ['trinntest']
for _f in ('src/js/ui/phone/04-kvote.js', 'src/js/ui/phone/09-vaer-post-salg-redning.js', 'src/js/ui/phone/03-regler.js', 'src/js/ui/phone/10-fartoy.js', 'src/js/ui/phone/05-rigg-innst-admin.js', 'src/js/ui/05k-ordbok.js', 'src/js/ui/07c-handbook.js', 'src/js/core/03l-room.js'): COVER.setdefault(_f, []).append('trinntest')
for _f in ('src/js/ui/phone/10-fartoy.js', 'src/js/ui/phone/14-act.js', 'src/js/ui/phone/13c-megler.js', 'src/js/ui/phone/04b-kvotemarked.js', 'src/js/ui/phone/11-rederi.js', 'src/js/core/03i-kvotemarked.js', 'src/js/core/09k-market.js'): COVER.setdefault(_f, []).append('romtest')
# the phone's back and home (Magnus 08.12.2026): the way back, the pages' own way up (data-up) and the home button's size
COVER['tests/telefontilbake.py'] = ['telefontilbake']
for _f in ('src/js/ui/phone/00-shell.js', 'src/js/ui/phone/06-render.js', 'src/js/ui/phone/14-act.js', 'src/js/ui/06f-fishguide.js', 'src/js/ui/phone/13b-nettet.js', 'src/js/ui/phone/13c-megler.js', 'src/js/ui/07b-first-trip.js', 'src/styles.css'): COVER.setdefault(_f, []).append('telefontilbake')
for _f in ('src/js/ui/04-panels-instruments.js', 'src/js/ui/07-guide.js', 'src/js/ui/phone/08-home-papers-merker.js'): COVER.setdefault(_f, []).append('kvotemaal')
# KM3 (the quota market in the Kvote app): the pages, the calls and the test
COVER['src/js/ui/phone/04b-kvotemarked.js'] = ['kvotemarkedtest', 'quotatest']
COVER['src/js/ui/10t-kvotemarked.js'] = ['kvotemarkedtest']
COVER['tests/kvotemarkedtest.py'] = ['kvotemarkedtest']
COVER['src/js/ui/phone/04-kvote.js'] = COVER['src/js/ui/phone/04-kvote.js'] + ['kvotemarkedtest']
for _f in ('src/js/ui/phone/04-kvote.js', 'src/js/core/03d-quota.js', 'src/js/ui/phone/09-vaer-post-salg-redning.js', 'src/js/core/03-simulation.js', 'tests/kvfulltest.py'): COVER.setdefault(_f, []).append('kvfulltest')   # KV1, steg 148
COVER['tests/unit/market3.test.mjs'] = []
# KM4 (the boat with or without her right, 11.11.2026): megletest plays the choice, the move and the yard's trade-in
for _f in ('src/js/ui/phone/14-act.js', 'src/js/ui/phone/10-fartoy.js'):
    COVER[_f] = COVER.get(_f, []) + ['megletest']
COVER['tests/unit/kvotemarked.test.mjs'] = []
COVER['tests/unit/tilstand.test.mjs'] = []   # steg 148b: the vessel ids and the fresh quota

# Turens linje (Ø8b S2, 08.11.2026): the trip's sums in fish() and finishHaul (05-vessels.js, 10-gear.js), the line made by tripSum and
# tripWhy (04-crew.js), on the landing note (07-guide.js portSlip) and in the deck log at the sale (08-actions.js sell). The pure part is in
# tests/unit/turlinje.test.mjs; turlinjetest jigs minute by minute and lands (`--kyst` with the whole coast). On lines of their own
LITE += ['turlinjetest']
COVER['tests/turlinjetest.py'] = ['turlinjetest']
COVER['tests/unit/turlinje.test.mjs'] = []
# HS2 (10.11.2026): the haill from the server as a copy of the grants (S.haillSrv), on lines of their own for the merge. The pure
# functions (haillStock, haillMirror) in tests/unit/haillsrv.test.mjs, the claim against a stand-in in kjoptest and guesttest, the database in sqltest
COVER['supabase/migrations/20261110180000_haill_use.sql'] = ['sqltest', 'kjoptest']; COVER['tests/unit/haillsrv.test.mjs'] = []
COVER['src/js/ui/phone/01-haill-fiske-service.js'] = COVER['src/js/ui/phone/01-haill-fiske-service.js'] + ['hailltest', 'kjoptest']
# HS3 (11.11.2026): trim, Skippertak and the yard done now given again to a save without them. The pure functions (backT, boostBack,
# givenKeep, giveSkip with an end) in tests/unit/shopback.test.mjs, the claim against a stand-in in kjoptest, the one clock in boostklokke
# (case D), the database in sqltest
COVER['supabase/migrations/20261111120000_shop_back.sql'] = ['sqltest', 'kjoptest']; COVER['tests/unit/shopback.test.mjs'] = []
# HS4 (11.11.2026): the server is the truth for haill and everything bought. The pure functions (haillFromSrv, boostSrv, srvToT) and
# the wheel's weights in tests/unit/haillfasit.test.mjs, the claim, the pub and the chapter's haill against a stand-in in fasittest
# (step 10 of kjoptest.py, run alone, 20 s), the database in sqltest. (kjoptest went out on time at 900 s twice 11.11.2026: it made
# its own address without no3d and drew every 3D frame; with no3d under KYST_LITE it takes 150 s)
COVER['supabase/migrations/20261111140000_haill_srv.sql'] = ['sqltest', 'fasittest']; COVER['tests/unit/haillfasit.test.mjs'] = []
LITE += ['fasittest']
for _f, _t in COVER_28.items(): COVER[_f] = COVER.get(_f, []) + [x for x in _t if x not in COVER.get(_f, [])]
COVER['tests/fasittest.py'] = ['fasittest']; COVER['tests/kjoptest.py'] = COVER.get('tests/kjoptest.py', ['kjoptest']) + ['fasittest']
for _f in ('src/js/ui/09-hand-fishing.js', 'src/js/ui/09b-pub.js', 'src/js/ui/10j-paint.js', 'src/js/core/09f-merker.js', 'src/js/ui/10i-shop.js'): COVER[_f] = COVER.get(_f, []) + ['fasittest']
for _f in ('src/js/core/04-crew.js', 'src/js/core/05-vessels.js', 'src/js/core/10-gear.js', 'src/js/ui/07-guide.js', 'src/js/ui/08-actions.js'):
    COVER[_f] = COVER.get(_f, []) + ['turlinjetest']

# The test edition (L1a, 10.11.2026): KYST_CHANNEL=test in build.mjs, cloud.json's block «test» and cloudCfg (10f-cloud.js), the label
# (10p-install.js). kanaltest builds dist-kanal/ itself and compares it with dist/. On lines of their own
LITE += ['kanaltest']
# hengtest: the watchdog in a Web Worker that tells of a hang itself (ui/11b-watchdog.js, L1d 10.11.2026); the error alert's channel,
# night and «down» are in sqltest (supabase/migrations/20261110190000_err_kanal_uptime.sql). On lines of their own
LITE += ['hengtest']
COVER['tests/hengtest.py'] = ['hengtest']
# the coast's pack in files of its own (steg 341): late, broken or not at all
for _f in ('tools/oppstart/kystdel.mjs', 'src/js/ui/11-boot.js', 'src/js/core/01-world.js', 'build.mjs', 'tests/kystpakketest.py'):
    COVER[_f] = COVER.get(_f, []) + ['kystpakketest']
COVER['src/js/ui/11b-watchdog.js'] = ['hengtest', 'errtest', 'boottest', 'sportest']
COVER['supabase/migrations/20261110190000_err_kanal_uptime.sql'] = ['sqltest']
COVER['src/js/ui/10f-cloud.js'] = COVER.get('src/js/ui/10f-cloud.js', []) + ['hengtest', 'vervtest']
for _f in ('src/js/ui/10f-cloud.js', 'src/js/core/09r-lag.js', 'src/js/core/09f-merker.js', 'src/js/ui/03-map.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['lag2fadder']))
for _f in ('src/js/ui/10x-lag.js', 'src/js/ui/05i-ukas.js', 'src/js/ui/09c-pubsoc.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['lagtest']))   # Stambordet (Fiskarlag 2 FL9, steg 210)
COVER['src/js/ui/10x-lag.js'] = list(dict.fromkeys(COVER.get('src/js/ui/10x-lag.js', []) + ['pubtest']))   # the link ?lag= and the fadder (Fiskarlag 2 FL8, steg 206)
COVER['src/js/ui/10i-shop.js'] = COVER.get('src/js/ui/10i-shop.js', []) + ['vervtest']
COVER['supabase/migrations/20261117180000_verv.sql'] = ['sqltest']
COVER['tests/vervtest.py'] = ['vervtest']
COVER['src/js/ui/phone/11-rederi.js'] = COVER.get('src/js/ui/phone/11-rederi.js', []) + ['navntest']
COVER['tests/navntest.py'] = ['navntest']
COVER['src/js/view3d/16-motion.js'] = COVER.get('src/js/view3d/16-motion.js', []) + ['krengtest']
COVER['tests/krengtest.py'] = ['krengtest']
COVER['tests/kanaltest.py'] = ['kanaltest']
for _f in ('build.mjs', 'src/data/cloud.json', 'src/js/ui/10f-cloud.js', 'src/js/ui/10p-install.js'):
    COVER[_f] = COVER.get(_f, []) + ['kanaltest']


# OPP5 (10.11.2026): the upgrades one can see on deck (tools/deck/oppgr.py -> deck-upg): oppshot draws the setter, the magazine, the net
# chute and the gaff on every coastal boat (3D, alone); the places and the parts' measures in tests/unit/oppmodell.test.mjs. On lines of
# their own, so a merge with the sessions that add to the lists above does not meet them
D3 += ['oppshot']
# TP2 (steg 109): the name's lettering and ink, and the home port for the others, in 3D (alone); on lines of their own for the merges
D3 += ['navnshot']; LONG['navnshot'] = 1800; COVER['tests/navnshot.py'] = ['navnshot']
for _f in ('src/js/view3d/13-instruments.js', 'src/js/vessel3d.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['navnshot']))
LONG['flaggshot'] = 3000   # (TP1: three pictures, the 20 stand-ins twice, the cap and #benchpeer; out on time at 900 s 13.11.2026, 2 036 s with two)
LONG['oppshot'] = 3600; LONG['trytest'] = 1800   # (trytest on the fast sjark, which takes pots: 14 checks in 900 s under SwiftShader, 10.11.2026)
COVER['tests/oppshot.py'] = ['oppshot']; COVER['tests/unit/oppmodell.test.mjs'] = []; COVER['tools/deck/oppgr.py'] = []; COVER['src/data/deck-upg.b64'] = ['oppshot']
for _f in ('src/js/view3d/10-gear.js', 'src/js/view3d/09-landing-deck.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['oppshot', 'trytest']))
COVER['src/js/view3d/25-controls.js'] = list(dict.fromkeys(COVER.get('src/js/view3d/25-controls.js', []) + ['trytest']))
# OB3 (11.11.2026): the setting and the gear aboard. The places are tried in Node (tests/unit/ombord.test.mjs, run first with the unit
# tests) and against the models in crewclip; the files that give them: the hands' pose (08-plants.js), the jigging places
# (13-instruments.js jigRail), where the gear goes over and the tubs (10-gear.js, 09-landing-deck.js, which the deck crew reads)
COVER['tests/unit/ombord.test.mjs'] = []
# OB4 (11.11.2026): the landing, the ice and her own crane with people, and the side to the quay. Tried in Node on every boat's model
# (tests/unit/lossing.test.mjs, run first with the unit tests) and in the page by crewclip (deckcrew.js is covered above); ombord.py takes
# the pictures and is run by hand
COVER['tests/unit/lossing.test.mjs'] = []
for _f in ('src/js/view3d/08-plants.js', 'src/js/view3d/13-instruments.js', 'src/js/view3d/10-gear.js', 'src/js/view3d/09-landing-deck.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['crewclip']))

# L1e (11.11.2026): the game's Content-Security-Policy (build.mjs CSP_OF, the breaches told by js/errtrap.js). csptest reads the
# policy in the built page, plays the first trip, the account and the shop under it and tries what an attacker would. tests/_env.py
# has the wait every test uses under the policy (wait_for_function without eval), so boottest covers it. On lines of their own
LITE += ['csptest']
COVER['tests/csptest.py'] = ['csptest']; COVER['tests/_env.py'] = COVER.get('tests/_env.py', []) + ['csptest', 'boottest']
COVER['tools/server/Caddyfile'] = COVER.get('tools/server/Caddyfile', [])
# #405 (20.12.2026): the software renderer of the 3D tests chosen in one place (tests/_env.py gl_args, KYST_GL=mesa). gltest checks the
# swap of the flags and that the browser draws with the renderer asked for. Without 3D of the game, so LITE. On lines of their own
LITE += ['gltest']
COVER['tests/gltest.py'] = ['gltest']; COVER['tests/_env.py'] = COVER.get('tests/_env.py', []) + ['gltest']
for _f in ('build.mjs', 'src/js/errtrap.js', 'src/data/cloud.json', 'src/index.html'):
    COVER[_f] = COVER.get(_f, []) + ['csptest']
# the opening's funnel from the saves (01.12.2026): the server's sum for admin (and the summary the game sends, guesttest, cloudtest)
COVER['supabase/migrations/20261201230000_apning.sql'] = ['sqltest']; COVER['tests/unit/apning.test.mjs'] = []
COVER['src/js/ui/10f-cloud.js'] = COVER.get('src/js/ui/10f-cloud.js', []) + ['guesttest']

# L1c (11.11.2026): the save gate. savestest starts the fixture's saves (tests/saves-fixture/, or the real ones tools/saves/fetch.py
# put in tests/saves/) four at a time and wants the one made broken on purpose stopped. On lines of their own
for _f in ('tests/savestest.py', 'tools/saves/fetch.py', 'tests/saves-fixture/lag.py', 'tests/saves-fixture/ny.json', 'tests/saves-fixture/flate.json', 'tests/saves-fixture/paa-land.json', 'tests/saves-fixture/broken/uten-posisjon.json', '.github/workflows/deploy.yml'):
    COVER[_f] = COVER.get(_f, []) + ['savestest']
# Step 102 (11.11.2026): the gate on our own server. gatetest runs tools/server/gate/gate.py as the server does, with a stand-in for the
# fetch: stop without the key, without saves and with one that does not start; go with healthy ones; the saves gone afterwards
for _f in ('tools/server/gate/gate.py', 'tests/gatetest.py', 'tests/savestest.py'):
    COVER[_f] = COVER.get(_f, []) + ['gatetest']


# The car ferries along the whole coast (Ø15 N3, 11.11.2026): core/05b-ferje.js sails src/data/ferje.json (tools/npc/ferje.py); ferrytest
# needs the whole coast in the build (tools/map/out/game), and the old tests with Senja's ferry in them cover the file too
LITE += ['ferrytest']
COVER['tests/ferrytest.py'] = ['ferrytest']; COVER['tests/unit/ferje.test.mjs'] = []
COVER['src/js/core/05b-ferje.js'] = ['ferrytest', 'colregtest', 'hulltest', 'npctest', 'boottest']; COVER['src/data/ferje.json'] = ['ferrytest', 'boottest']
D3 += ['kystshot', 'kystshot_st']; COVER['tests/kystshot.py'] = ['kystshot', 'kystshot_st']; COVER['tests/kystshot_st.py'] = ['kystshot_st']   # (Ø15 N4: the coastal route's ship and an express boat at their quays in 3D)
D3 += ['npcshot', 'npcshot_st']; COVER['tests/npcshot.py'] = ['npcshot', 'npcshot_st']; COVER['tests/npcshot_st.py'] = ['npcshot_st']   # (Ø15 N7: the NPC fleet's ship models in 3D)
for _k in ('ferje34', 'ferje64', 'ferje112', 'hurtig', 'passasjer', 'kystrute'): COVER['src/data/ship-%s.b64' % _k] = ['npcshot', 'npcshot_st']; COVER['tools/ships/%s.py' % _k] = ['npcshot']
COVER['tools/ships/shiplib.py'] = ['npcshot', 'npcshot_fisk']; COVER['tools/ships/lukketferje.py'] = ['npcshot']
# (N7's second part, 13.11.2026: the coast's fishing boats by their gear; npcshot_skip.py, the merchant ships, needs a build with their
# lines in the page and is run by hand until N5 adds them)
LITE += ['kaiover']; VECB.append('kaiover'); COVER['tests/kaiover.py'] = ['kaiover']   # (steg 36: no quay built out over another boat's place)
for _f in ('src/js/core/05-vessels.js', 'src/js/core/07-harbours.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['kaiover']))
D3 += ['npcshot_fisk']; VECB.append('npcshot_fisk'); LONG['npcshot_fisk'] = 4500; COVER['tests/npcshot_fisk.py'] = ['npcshot_fisk']; COVER['tests/npcshot.py'] = COVER['tests/npcshot.py'] + ['npcshot_fisk']
for _k in ('snurrevad', 'not', 'tral', 'teine', 'autoline'): COVER['src/data/ship-%s.b64' % _k] = ['npcshot_fisk']
for _k in ('snurrevad', 'notbat', 'reketral', 'teine', 'autoline', 'fisklib'): COVER['tools/ships/%s.py' % _k] = ['npcshot_fisk']
# (the merchant ships and the leisure boats are not in the page until N5 and N6 add their lines: no test of run.py can see them, so
# their files are in no list here. Their pictures are npcshot_skip.py's, run by hand with KYST_DIST on a build of the test's own with
# the lines (its docstring), and their models' checks are `python3.11 tools/ships/<model>.py check`; N5 and N6 give them their tests)
for _k in ('last', 'tank', 'cruise', 'fritid', 'seil'): COVER['src/data/ship-%s.b64' % _k] = []; COVER['tools/ships/%s.py' % _k] = []
for _f in ('src/js/view3d/20-trawl-seine.js', 'src/js/view3d/22-docks-air.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['npcshot', 'npcshot_fisk']))
COVER['src/data/ferje.json'] += ['kystshot', 'kystshot_st']; COVER['src/js/core/05b-ferje.js'] += ['kystshot', 'kystshot_st']
# Ø13 K1 (11.11.2026): the fine ground along the sea, the layer 'fin'. fintest: Low and Middle fetch and unpack nothing, High does;
# fin.test.mjs (unit) the reading. finshot is pictures for the eye (before and after), run by hand
COVER['tests/fintest.py'] = ['fintest']; COVER['tests/finshot.py'] = []; COVER['tools/map/fin.py'] = []; COVER['tests/unit/fin.test.mjs'] = []
COVER['src/js/view3d/04-vec-packs.js'] = COVER.get('src/js/view3d/04-vec-packs.js', []) + ['fintest']
COVER['src/js/view3d/02-mesh-terrain.js'] = COVER.get('src/js/view3d/02-mesh-terrain.js', []) + ['fintest']
COVER['src/js/core/01b-mapdata.js'] = COVER.get('src/js/core/01b-mapdata.js', []) + ['fintest']
# Ø11.8 (11.11.2026): the speed limits and the cardinal marks (core/05e-sjovei.js fartAt, farvLook; the chart's layer in ui/03a-chart.js)
LITE += ['farttest']
LITE += ['aerendshot']   # the small errands in the Mannskap app (steg 45a)
COVER['tests/aerendshot.py'] = ['aerendshot']; COVER['tests/unit/aerend.test.mjs'] = []
for _f in ('src/js/ui/phone/13-mannskap-bank-meld.js', 'src/js/ui/phone/14-act.js', 'src/js/core/14-crewlife.js'): COVER[_f] = COVER.get(_f, []) + ['aerendshot']
LITE += ['laerlingshot']   # the apprentice in the crew exchange and on his card in the Mannskap app (steg 45b)
COVER['tests/laerlingshot.py'] = ['laerlingshot']; COVER['tests/unit/laerling.test.mjs'] = []
for _f in ('src/js/ui/phone/13-mannskap-bank-meld.js', 'src/js/ui/phone/14-act.js', 'src/js/core/14-crewlife.js'): COVER[_f] = COVER.get(_f, []) + ['laerlingshot']
LITE += ['avtaleshot']   # Ø11.9 the employment agreement in the Mannskap app (steg 27)
COVER['tests/avtaleshot.py'] = ['avtaleshot']; COVER['tests/unit/arbeidsavtale.test.mjs'] = []
for _f in ('src/js/ui/phone/13-mannskap-bank-meld.js', 'src/js/core/04-crew.js', 'src/js/ui/phone/14-act.js'): COVER[_f] = COVER.get(_f, []) + ['avtaleshot']
# (Jonas 09.12.2026, «Flytt mannskap»: crewMove and the button on the hand's card)
for _f in ('src/js/ui/phone/13-mannskap-bank-meld.js', 'src/js/core/04-crew.js', 'src/js/ui/phone/14-act.js', 'tests/mannskapflytt.py'): COVER[_f] = COVER.get(_f, []) + ['mannskapflytt']
COVER['tests/farttest.py'] = ['farttest']; COVER['src/data/fart.json'] = ['farttest']; COVER['src/data/fart-r.b64'] = ['farttest']; COVER['tools/fart/fart.py'] = []; COVER['src/js/ui/03a-chart.js'] = COVER.get('src/js/ui/03a-chart.js', []) + ['farttest']
for _f in ('src/js/core/05e-sjovei.js', 'src/js/core/14b-sikkerhet.js', 'src/js/ui/03-map.js', 'src/js/ui/04-panels-instruments.js'): COVER[_f] = COVER.get(_f, []) + ['farttest']

# Folk 2, FB6 (steg 124): the new skinned figure (folk2.b64) read by the game and shown in the wardrobe behind #folk2. folk2shot is the
# wardrobe's pictures and the shader's skinning against the processor's on WebGL 2 and 1 (no 3D view: LITE); the unit test
# (tests/unit/figpose.test.mjs) holds figpose.js to kropp.py's numbers (figpose.fasit.json, written by tools/harbour/kropp_fasit.py)
LITE += ['folk2shot']
COVER['tests/folk2shot.py'] = ['folk2shot']; COVER['src/js/figpose.js'] = ['folk2shot', 'f1test']; COVER['src/data/folk2.b64'] = ['folk2shot', 'boottest']
COVER['tests/unit/figpose.test.mjs'] = []; COVER['tests/unit/figpose.fasit.json'] = []; COVER['tools/harbour/kropp_fasit.py'] = []; COVER['tests/unit/figjoints.test.mjs'] = []
# (FB7, steg 125: the new people on deck; folk2deck counts the draw calls, the hands, the lengths and the time, folk2diag prints tables)
COVER['tests/unit/dekkplan.test.mjs'] = []; COVER['tools/deck/dekkplan.py'] = []; COVER['tools/deck/dekkforslag.py'] = []; COVER['tests/folk2klipp.py'] = []; COVER['tests/unit/arbeidssone.test.mjs'] = []; COVER['tests/folk2maal.py'] = ['folk2maal']; COVER['tests/unit/ventregel.test.mjs'] = []; COVER['tests/lemmer.py'] = COVER['tests/lemmer.py'] + ['folk2maal']; D3 += ['folk2maal']; LONG['folk2maal'] = 2700   # (steg 125 sixth: the fixed sweep, the gate for the hands and the things; 52 poses and nine scenes, about 20 min)
COVER['tests/folk2deck.py'] = ['folk2deck']; COVER['tests/folk2diag.py'] = []; COVER['tests/folk2boats.py'] = []; COVER['tests/folk2poses.py'] = []; COVER['tests/folk2live.py'] = []; COVER['tests/unit/figprofil.test.mjs'] = []
for _f in ('src/js/view3d/08-plants.js', 'src/js/view3d/12-skiff.js', 'src/js/view3d/18-setup.js', 'src/js/figpose.js', 'src/js/deckcrew.js'): COVER.setdefault(_f, []).append('folk2deck')
# the line tubs and the stools on deck (steg 125f): the deck crew's account of the tubs through a set and a haul
for _f in ('src/js/deckcrew.js', 'src/js/view3d/09-landing-deck.js', 'src/js/view3d/10-gear.js'): COVER.setdefault(_f, []).append('stamper3d')
for _f in ('src/js/view3d/08-plants.js', 'src/js/view3d/20-trawl-seine.js', 'src/js/view3d/09-landing-deck.js', 'src/js/figpose.js', 'src/js/deckcrew.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['folk2maal']))
for _f in ('src/js/ui/10g-wardrobe.js', 'src/js/vessel3d.js'): COVER[_f] = COVER.get(_f, []) + ['folk2shot']
# (wpchiptest, 17.11.2026: «Slett punkt» by the point in the chart, tilbakemelding #128)
LITE += ['wpchiptest']; COVER['tests/wpchiptest.py'] = ['wpchiptest']
COVER['src/js/ui/03b-route.js'] = list(dict.fromkeys(COVER.get('src/js/ui/03b-route.js', []) + ['wpchiptest']))
# (utryggtest, 17.11.2026: the yellow legs at the start)
for _f in ('src/js/ui/08-actions.js', 'src/js/ui/03b-route.js', 'tests/utryggtest.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['utryggtest']))

# (15.11.2026) allesteder walks every harbour, rorbu and naust along the coast: 45-70 minutes, so 900 s stopped it every night
LONG['allesteder'] = 5400
# (16.11.2026, when 118 was merged, as the queue asked) the race's migration, steg 126's site file and tool, steg 121's foot test
COVER['supabase/migrations/20261113200000_kapplop.sql'] = ['sqltest']
COVER['supabase/migrations/20261117000000_kalender_2026.sql'] = ['sqltest']; COVER['tests/kalendertest.py'] = ['kalendertest']; COVER['tests/unit/kalender.test.mjs'] = []
for _f in ('src/js/core/01-world.js', 'src/js/ui/02-format-state.js', 'src/js/ui/11-boot.js'): COVER[_f] = COVER.get(_f, []) + ['kalendertest']   # the calendar of the shared clock and the years of a save (16.11.2026)
COVER['supabase/migrations/20261116200000_rank_fs.sql'] = ['sqltest']; COVER['supabase/migrations/20261116220000_toplist_lang.sql'] = ['sqltest']   # RANK1-c (steg 134): top_list 'fs'
COVER['src/js/ui/phone/09-vaer-post-salg-redning.js'] = COVER.get('src/js/ui/phone/09-vaer-post-salg-redning.js', []) + ['profiltest']
COVER['src/data/siteout.json'] = ['rorbutest', 'placetest']; COVER['tools/rorbu/siteout.py'] = []
# tilbakemelding #185 (18.11.2026): shop-checkout verify, its rule (sessionVerdict, unit test kjop.test.mjs) and its limit (shop_verify_slot)
COVER['supabase/functions/_shared/issue.mjs'] = ['unit']; COVER['tests/unit/issue.test.mjs'] = ['unit']; COVER['supabase/functions/admin-github/index.ts'] = []
COVER['supabase/functions/_shared/kjop.mjs'] = ['unit']; COVER['tests/unit/kjop.test.mjs'] = ['unit']; COVER['supabase/migrations/20261118180000_kjop_verify.sql'] = ['sqltest']
# The Cold Blue's legal pages and checkout (steg 235): the pages in English (juss.test.mjs, cloudtest), the Checkout params (kasse.test.mjs)
for _f in ('src/legal/terms.html', 'src/legal/privacy.html', 'src/legal/sources.html', 'src/legal/contact.html'): COVER[_f] = ['unit', 'cloudtest']
for _f in ('src/legal/vilkar.html', 'src/legal/personvern.html', 'src/legal/kilder.html', 'src/legal/kontakt.html'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['unit']))
COVER['tests/unit/juss.test.mjs'] = ['unit']; COVER['tests/unit/kasse.test.mjs'] = ['unit']; COVER['tests/unit/samtykkealder.test.mjs'] = ['unit']; COVER['src/js/core/00b-game-site.js'] = list(dict.fromkeys(COVER.get('src/js/core/00b-game-site.js', []) + ['unit', 'cloudtest'])); COVER['src/js/ui/01-i18n.js'] = list(dict.fromkeys(COVER.get('src/js/ui/01-i18n.js', []) + ['unit', 'cloudtest']))
COVER['supabase/functions/shop-checkout/index.ts'] = COVER.get('supabase/functions/shop-checkout/index.ts', []) + ['unit']
D3 += ['fotgli']; LONG['fotgli'] = 2400; COVER['tests/fotgli.py'] = ['fotgli']; COVER['tests/unit/fotgli.test.mjs'] = []
LITE += ['bwtest']   # the Black Week pack and the gift in Kaiboden and in the confirmation, both formats (steg 156, 27.11.2026)
COVER['tests/bwtest.py'] = ['bwtest']; COVER['supabase/migrations/20261127130000_blackweek.sql'] = ['sqltest']
for _f in ('src/js/ui/10i-shop.js', 'src/js/ui/10u-hopp.js', 'src/js/ui/phone/00-shell.js', 'src/js/ui/phone/01-haill-fiske-service.js', 'src/js/ui/phone/06-render.js', 'src/js/ui/phone/14-act.js', 'src/js/core/03-simulation.js'): COVER[_f] = COVER.get(_f, []) + ['bwtest']
COVER['supabase/migrations/20261127131000_lop_trim.sql'] = ['sqltest']
# steg 270 (21.12.2026): romjula, the calendar, the starter pack and the Christmas edition of the pack in Kaiboden, both formats
LITE += ['romjultest']
COVER['tests/romjultest.py'] = ['romjultest']; COVER['supabase/migrations/20261221150000_romjul.sql'] = ['sqltest']
for _f in ('src/js/core/03t-tilbud.js', 'src/js/ui/10ia-romjul.js', 'src/js/ui/10i-shop.js', 'src/js/ui/10u-hopp.js', 'src/js/ui/phone/00-shell.js', 'src/js/ui/phone/01-haill-fiske-service.js', 'src/js/ui/phone/14-act.js'):
    COVER[_f] = COVER.get(_f, []) + ['romjultest']
# (one starter pack per account, 21.12.2026: what a request for its page gets, and the database's own lock in sqltest's «Startpakken:» lines)
COVER['supabase/functions/_shared/forstekjop.mjs'] = ['unit']; COVER['tests/unit/forstekjop.test.mjs'] = ['unit']
# steg 296 (22.12.2026): Santa's parcels on the chart and aboard, the nisse's gift, the red hats, both formats
LITE += ['jultest']; COVER['tests/jultest.py'] = ['jultest']
for _f in ('src/js/core/05c-air.js', 'src/js/ui/06d-season-folk.js', 'src/js/ui/03-map.js', 'src/js/core/09i-look.js', 'src/js/ui/10g-wardrobe.js'): COVER[_f] = COVER.get(_f, []) + ['jultest']
# steg 271 (22.12.2026): juleflagget, the flag won with six hatches: the card and the paint shop in romjultest, the database's trigger,
# the accounts that had six already and what the others are sent in sqltest's «Juleflagget:» lines, and the flag on the boats in 3D
D3 += ['julflagg3d']; COVER['tests/julflagg3d.py'] = ['julflagg3d']; COVER['supabase/migrations/20261222100000_juleflagg.sql'] = ['sqltest']
for _f in ('src/js/ui/10j-paint.js', 'src/js/vessel3d.js'): COVER[_f] = COVER.get(_f, []) + ['romjultest', 'julflagg3d']
COVER['src/js/view3d/13-instruments.js'] = COVER.get('src/js/view3d/13-instruments.js', []) + ['julflagg3d']
for _f in ('src/js/deckcrew.js', 'src/js/view3d/08-plants.js', 'src/js/view3d/20-trawl-seine.js'):
    COVER[_f] = COVER.get(_f, []) + ['fotgli']

# FB8, first part (25.12.2026): from pose to pose without a jump, the eyes on the work, the breath and the weight (deckcrew.js LIV)
D3 += ['folkliv']; COVER['tests/folkliv.py'] = ['folkliv']; COVER['tests/unit/folkliv.test.mjs'] = []
for _f in ('src/js/deckcrew.js', 'src/js/figpose.js', 'src/js/view3d/08-plants.js', 'src/js/view3d/20-trawl-seine.js'):
    COVER[_f] = COVER.get(_f, []) + ['folkliv']


# The same key twice in the COVER literal: Python keeps the last one, so the tests of the first were silently lost (15.11.2026:
# 25-controls.js lost helmjit, teleport3d, benchshot, profshot and f1test; 05-rigg-innst-admin.js lost admintest). run.py stops on it.
# Driften billig og stabil (D1–D2, 17.11.2026): cloudRpc's wait and time limit, save_beat every 15 s, pos_put once a minute with the relay
for _f in ('src/js/ui/10f-cloud.js', 'src/js/ui/10h-world.js', 'tests/nedetest.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['nedetest']))
for _f in ('src/js/core/06h-plan2-engine.js', 'tests/planstartkai.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['planstartkai']))
for _f in ('src/js/core/06k-plan3.js', 'src/js/ui/05d-plan2.js', 'tests/planflerestamper.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['planflerestamper']))
# Out through the door again after being inside (deckcrew.js, 25.12.2026; PR #1038).
LITE += ['dorut']
for _f in ('src/js/deckcrew.js', 'tests/dorut.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['dorut']))
for _f in ('src/js/ui/10f-cloud.js', 'tests/lagrefeiltest.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['lagrefeiltest']))
for _f in ('src/js/ui/10f-cloud.js', 'src/js/ui/02-format-state.js', 'tests/lagerfulltest.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['lagerfulltest']))
COVER['supabase/migrations/20261211150000_tech_save.sql'] = ['sqltest']
# The watch on the database and the server's numbers (steg 138, 17.11.2026)
for _f in ('tools/server/vakt/vakt.sh', 'tools/server/vakt/setup.sh', 'tools/server/status.sh', 'tools/server/setup.sh', 'tests/vakttest.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['vakttest']))

# Autonav 2.0 F1 (steg 141, 23.11.2026): farbarhetskartet (17-farbar.js). Nothing of the game calls it yet, so what it can break is the
# shared script scope (boottest, trip2). Its own checks: tests/unit/farbar.test.mjs (run first with the unit tests), and
# tools/autonav/farsjekk.py, which holds it against the bench's observer along the bench's stretches (by hand: it needs dist-vec/)
COVER['src/js/core/17-farbar.js'] = ['boottest', 'trip2']; COVER['tests/unit/farbar.test.mjs'] = []
# Autonav 2.0 F2 (steg 142, 24.11.2026): banen and the planner (17b-bane.js, 17c-plan.js). Called only by the bench and behind the flag
# (planOn), so what they can break in the game is the page itself (one script) and a trip (sail asks whether the plan has a bane)
COVER['src/js/core/17b-bane.js'] = ['boottest', 'trip2']; COVER['src/js/core/17d-styr.js'] = ['boottest', 'trip2', 'autonav2']; COVER['tests/autonav2.py'] = ['autonav2']; COVER['tests/unit/styr.test.mjs'] = []; COVER['src/js/core/17c-plan.js'] = ['boottest', 'trip2']; COVER['tests/unit/bane.test.mjs'] = []; COVER['tests/unit/plan.test.mjs'] = []; COVER['tests/unit/autonavlaas.test.mjs'] = []
COVER['src/js/core/17e-hovedled.js'] = COVER['src/js/core/17f-kortvei.js'] = ['boottest', 'trip2', 'autonav2']; COVER['src/data/hovedled.b64'] = ['boottest', 'autonav2']; COVER['tests/unit/hovedled.test.mjs'] = COVER['tests/unit/ferdigvei.test.mjs'] = []   # the net of fairways for the long ways (steg 144); its search is tested in Node
for _f in ('tools/autonav/farsjekk.py', 'tools/autonav/farsjekk.js'): COVER[_f] = []
# Steg 142, punkt 2 (26.11.2026): needs dist-vec/ and is run by hand (why there is no bane)
COVER['tools/autonav/hvorfor.py'] = []

# The handbook's pages (OV1, 14.12.2026, docs/planer/handbok-oppslagsverk.md): the facts in the core (the unit test handbok.test.mjs holds
# every mark of every page), the pages in the game and the reader of the page files, all seen by hbtest (the pages fetched, found and shown)
for _f in ('src/js/ui/07d-oppslag.js', 'src/js/core/18-fakta.js', 'tools/handbok/sider.mjs'): COVER[_f] = ['hbtest']
# (OV2: the search reads the fish guide, Lær mer and the item cards, and opens them there; hbtest point 7 tries each)
for _f in ('src/js/ui/06f-fishguide.js', 'src/js/ui/phone/03-regler.js', 'src/js/ui/phone/14-act.js', 'src/js/ui/05a-itemcard.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['hbtest']))

# The «?» in every menu (steg 244, ui/07e-hjelpknapp.js, sak #629): the title bar, the drawer's head, the handbook page it opens and the
# field «flater» of the page files, all seen by hjelpknapptest (the unit test hjelpknapp.test.mjs holds the field and the menus)
LITE += ['hjelpknapptest']
COVER['tests/hjelpknapptest.py'] = ['hjelpknapptest']; COVER['src/js/ui/07e-hjelpknapp.js'] = ['hjelpknapptest']
for _f in ('src/js/ui/07d-oppslag.js', 'tools/handbok/sider.mjs', 'src/js/ui/07c-handbook.js', 'src/js/ui/10c-dock.js', 'src/js/ui/phone/06-render.js',
           'src/js/ui/phone/14-act.js', 'src/styles.css', 'src/index.html'):
    COVER[_f] = COVER.get(_f, []) + ['hjelpknapptest']

# «Hvorfor?» by the refusals and «Les mer» in Ordboka (OV5, steg 244): one check per link, in both formats and a phone, both languages
LITE += ['hvorfortest']
COVER['tests/hvorfortest.py'] = ['hvorfortest']
for _f in ('src/js/ui/07e-hjelpknapp.js', 'src/js/ui/05k-ordbok.js', 'src/js/ui/07c-handbook.js', 'src/js/ui/03b-route.js', 'src/js/ui/05d-plan2.js',
           'src/js/ui/phone/04-kvote.js', 'src/js/ui/phone/09-vaer-post-salg-redning.js', 'src/js/ui/08-actions.js', 'src/js/ui/07-guide.js', 'tools/handbok/sider.mjs'):
    COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['hvorfortest']))

# «?» on the surfaces without a head (OV8, steg 249): the strip's card and the box, the plotter, the deck log, the naust and the pub in
# 3D, in both formats and a phone. In D3 (the rooms refuse #no3d)
D3 += ['flatehjelp']
COVER['tests/flatehjelp.py'] = ['flatehjelp']
# ▶ by the chart keeps «Kast loss»'s stops (a leg over land, too little diesel), found by OV8's cross-check
LITE += ['spillsperre']; COVER['tests/spillsperre.py'] = ['spillsperre']; COVER['src/js/ui/03b-route.js'] = list(dict.fromkeys(COVER.get('src/js/ui/03b-route.js', []) + ['spillsperre']))
for _f in ('src/js/ui/07e-hjelpknapp.js', 'src/js/ui/04-panels-instruments.js', 'src/js/ui/08-actions.js', 'src/js/ui/06-logbook.js', 'src/js/ui/09c-naust3d.js',
           'src/js/ui/09b-pub.js', 'src/styles.css'):
    COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['flatehjelp']))

# The handbook's web pages (OV4, steg 243, tools/handbok/nett.mjs): the pages in both languages, the addresses, the sitemap, robots.txt,
# the test edition's noindex, the weight, «Åpne i spillet» (?hb=, ui/11-boot.js) and «Del lenke» (ui/07d-oppslag.js), all seen by
# handboknett (a page file, src/handbok/<id>.json, is covered as 07d-oppslag.js is, _Cover below)
LITE += ['handboknett']
for _f in ('src/js/ui/05k-ordbok.js', 'tools/handbok/sider.mjs'): COVER[_f] = COVER.get(_f, []) + ['admintest']   # (OV7: build.mjs reads them for the admin's handbook card)
for _f in ('tests/handboknett.py', 'tools/handbok/nett.mjs', 'src/handbok/side.html', 'src/handbok/side.css', 'src/js/core/00b-game-site.js', 'src/js/ui/07d-oppslag.js',
           'tools/handbok/sider.mjs', 'src/js/ui/11-boot.js', 'src/js/ui/phone/14-act.js', 'build.mjs', 'src/brand/logo.svg', 'src/brand/logo-en.svg'):
    COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['handboknett']))


class _Cover(dict):
    """COVER, asked for a patch note in a file of its own (src/js/ui/phone/patch/<id>.json, steg 238): such a file is new with every
    change and can stand in no list, so it is covered as the patch notes' own file is. Everything else as a plain dict."""
    NOTAT = re.compile(r'^src/js/ui/phone/patch/[^/]+\.json$'); LISTE = 'src/js/ui/phone/07-patch.js'
    # (and a page of the handbook, src/handbok/<id>.json, OV1 14.12.2026: one file a page, covered as the file that shows them)
    SIDE = re.compile(r'^src/handbok/[^/]+\.(?:json|md)$'); VISER = 'src/js/ui/07d-oppslag.js'
    def _k(self, f): return f if not isinstance(f, str) else self.LISTE if self.NOTAT.match(f) else self.VISER if self.SIDE.match(f) else f
    def __contains__(self, f): return dict.__contains__(self, self._k(f))
    def __getitem__(self, f): return dict.__getitem__(self, self._k(f))
    def get(self, f, d=None): return dict.get(self, self._k(f), d)


COVER = _Cover(COVER)


def cover_dups():
    import ast
    dups = []
    for n in ast.walk(ast.parse(open(os.path.abspath(__file__)).read())):
        if isinstance(n, ast.Dict):
            ks = [k.value for k in n.keys if isinstance(k, ast.Constant)]
            dups += sorted({k for k in ks if ks.count(k) > 1})
    return dups


def changed_tests():
    git = lambda *a: subprocess.run(['git'] + list(a), cwd=ROOT, capture_output=True, text=True).stdout.split()
    files = sorted(set(git('diff', '--name-only', 'HEAD') + git('ls-files', '--others', '--exclude-standard')))
    out = []
    for f in files:
        if f in COVER: out += COVER[f]
        elif f.startswith('tests/') and f.endswith('.py') and os.path.basename(f)[:-3] in D3 + LITE: out.append(os.path.basename(f)[:-3])
        elif f.startswith('src/admin/'): out.append('admintest')   # (a part deleted or renamed: no longer on disk for the walk above)
        elif f.startswith('src/'): out.append('trip2')
    return files, list(dict.fromkeys(out))


# (an addition in brackets, «errors (phone): [...]», counts too: tests/hudtest.py writes the device that way, and before 16.12.2026
# a page error there did not make the test red, #771)
ERRS = re.compile(r'^\s*(?:errors|sidefeil|page ?errors?)(?:\s*\([^)\n]*\))?\s*:?\s*(\[.*\])\s*$', re.I)


def sidefeil(name, lines):
    """The page errors test `name` printed: «errors: [...]», «sidefeil [...]», «page error(s): [...]», and for trip2 and tut a bare
    list. An empty list is none. The one rule: tools/regresjon/saker.py asks it too, so a fault in the game is never sorted as the
    test machine's (16.12.2026, Codex on PR #769: the two had their own patterns and did not agree)."""
    out = []
    for l in lines:
        m = ERRS.match(l)
        if not m and name in ('trip2', 'tut'): m = re.match(r'^\s*(\[.*\])\s*$', l)   # they print the page errors as a bare list
        if m and m.group(1).strip() != '[]': out.append(m.group(1))
    return out


# The one line tests/_env.py writes when KYST_GL is set and the browser got the renderer asked for («   gl: ANGLE (…)», #405). It is
# not output of the test's own: dbg23o, which must print nothing, is still silent with it. «FEIL gl: …» (the wrong renderer) is not
# this line and stays what it is. The one rule: tools/regresjon/saker.py asks it too.
GLLINJE = re.compile(r'^   gl: [^\n]*\n?', re.M)
def stille(out):
    """True when a test printed nothing of its own."""
    return not GLLINJE.sub('', out or '').strip()


def run(name, lite):
    env = dict(os.environ, KYST_LITE='1' if lite else '0', PYTHONUNBUFFERED='1')
    t0 = time.time(); log = os.path.join(LOGS, name + '.txt')
    try:
        p = subprocess.run([sys.executable, os.path.join(HERE, name + '.py')], cwd=ROOT, env=env, capture_output=True, text=True, timeout=LONG.get(name, 900) * float(os.environ.get('KYST_TIDSFAKTOR') or 1))   # (KYST_TIDSFAKTOR: GitHub's machines in regresjon.yml draw SwiftShader slower; tut went past 3600 s there 19.11.2026)
        out, code = p.stdout + p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        out, code = (e.stdout or b'').decode() if isinstance(e.stdout, bytes) else (e.stdout or ''), 'tid'
    dt = time.time() - t0
    open(log, 'w').write(out)
    lines = out.splitlines()
    ok = sum(1 for l in lines if l.startswith('OK'))
    bad = [l for l in lines if l.startswith('FEIL') or l.startswith('FAIL')]
    why = []
    if code == 'tid': why.append('gikk ut på tid')
    elif code != 0: why.append('avsluttet med kode ' + str(code))
    if 'Traceback' in out: why.append('Python-feil: ' + next((l for l in reversed(lines) if l.strip()), '')[:200])
    for e in sidefeil(name, lines): why.append('sidefeil: ' + e[:200])
    if name in MUST and MUST[name][0] not in out: why.append(MUST[name][1])
    if name == 'dbg23o' and not stille(out): why.append('dbg23o skrev ut noe')
    status = 'FEIL' if bad or why else ('LES' if name in READ and not ok else 'OK')
    return {'name':name, 'lite':lite, 'dt':dt, 'ok':ok, 'bad':bad, 'why':why, 'status':status, 'tail':lines[-12:]}


# A5 (docs/planer/verktoy-fra-game-studios.md, Ø2 05.11.2026): one line per test per run, so «flaky» becomes a number: date, branch,
# commit, test, OK/FEIL/LES, seconds, 3D or not, beside another test or alone, and the first red line. The file is in git with
# merge=union (.gitattributes): the containers are thrown away when a session ends, and a session's runs are where «red once, green
# alone» is seen, so it is committed with the work and the sessions' lines add up when branches are merged. «historikk» also reads the
# regressions' copies from before (docs/regresjon/<date>/historikk.tsv) and counts a line once. KYST_NOHIST=1 leaves it alone
HIST = os.path.join(HERE, 'historikk.tsv')


def history(r):
    if os.environ.get('KYST_NOHIST') == '1': return
    git = lambda *a: subprocess.run(['git'] + list(a), cwd=ROOT, capture_output=True, text=True).stdout.strip()
    first = (r['bad'] or r['why'] or [''])[0].replace('\t', ' ').replace('\n', ' ').strip()[:160]
    try:
        with open(HIST, 'a') as f:
            f.write('\t'.join([time.strftime('%Y-%m-%d %H:%M'), git('rev-parse', '--abbrev-ref', 'HEAD'),
                               git('rev-parse', '--short', 'HEAD') + ('+' if git('status', '--porcelain', '--', 'src', 'tests', 'build.mjs', ':!tests/historikk.tsv') else ''),   # (+: with changes not committed)
                               r['name'], r['status'], '%.0f' % r['dt'], 'lite' if r['lite'] else '3d', 'samtidig' if r.get('beside') else 'alene', first]) + '\n')
    except OSError: pass


def flaky():
    import glob
    lines, seen = [], set()
    for f in sorted(glob.glob(os.path.join(ROOT, 'docs', 'regresjon', '*', 'historikk.tsv'))) + [HIST, os.path.join(HERE, 'out', 'historikk.tsv')]:
        if not os.path.exists(f): continue
        for l in open(f):
            k = '\t'.join(l.rstrip('\n').split('\t')[:7])   # (the first seven columns: the older copies have no more)
            if l.strip() and k not in seen: seen.add(k); lines.append(l)
    rows = sorted(l.rstrip('\n').split('\t') for l in lines)
    by, mix, beside, last = {}, set(), {}, {}
    for r in rows:
        if len(r) < 5: continue
        by.setdefault(r[3], []).append(r[4]); mix.add((r[3], r[2], r[4]))
        if r[4] == 'FEIL':
            if len(r) > 7 and r[7] == 'samtidig': beside[r[3]] = beside.get(r[3], 0) + 1
            if len(r) > 8 and r[8]: last[r[3]] = r[8]
    # «ustabil» only where the same commit was both green and red: a red that turned green after a change is a fix, not a flake
    flak = {n for (n, c, st) in mix if st == 'FEIL' and (n, c, 'OK') in mix}
    print('%-16s %6s %5s  %s' % ('test', 'kjørt', 'røde', 'mønster (O grønn, F rød, L les; eldst først; «ustabil»: grønn og rød på samme commit)'))
    for n, st in sorted(by.items(), key=lambda kv: (-sum(s == 'FEIL' for s in kv[1]) / len(kv[1]), kv[0])):
        print('%-16s %6d %5d  %s%s%s%s' % (n, len(st), sum(s == 'FEIL' for s in st), ''.join({'OK': 'O', 'FEIL': 'F'}.get(s, 'L') for s in st[-40:]),
              '  ustabil' if n in flak else '', ('  (%d av de røde ved siden av en annen test)' % beside[n]) if n in beside else '', ('  siste: ' + last[n][:80]) if n in last else ''))
    if flak: print('\nUstabile: ' + ', '.join(sorted(flak)))


def report(r):
    history(r)
    mode = 'uten 3D' if r['lite'] else 'med 3D'
    print('%-4s %-12s %5.0f s  %s%s' % (r['status'], r['name'], r['dt'], mode, ('  · %d OK' % r['ok']) if r['ok'] else ''), flush=True)
    for l in r['bad']: print('       ' + l[:300])
    for w in r['why']: print('       ' + w)
    if r['status'] == 'LES':
        for l in r['tail']: print('       | ' + l[:200])


# what the unit tests read: the core, the boat models (tests/unit/vessel3d.test.mjs builds every model from src/data/ in Node, 01.11.2026),
# the fishing data (tests/unit/fiske.test.mjs, B1 01.11.2026), and the fishing grounds (tests/unit/felt.test.mjs, Ø14 F1 08.11.2026)
UNIT_SRC = ('src/js/core/', 'tests/unit/', 'src/js/vessel3d.js', 'src/js/figpose.js', 'src/data/folk2.b64', 'src/js/deckcrew.js', 'src/data/boat-', 'src/data/fiske.json', 'src/data/fiske-arter.json', 'tools/npc/fiske.py', 'src/data/rules.json', 'build.mjs', 'src/data/felt', 'tools/npc/felt.py',
  'src/js/ui/07d-oppslag.js', 'tools/handbok/', 'src/handbok/')   # (OV2: the handbook's search is tried in Node, tests/unit/hbsok.test.mjs, on the pages as the build reads them)
# (15.12.2026: the judgement in «Til avgjørelse» and the audit of the saves are tried in Node too: juksvurdering, bokrevisjon)
UNIT_SRC = UNIT_SRC + ('src/admin/visning/vurdering.js', 'supabase/functions/save-audit/audit.mjs')


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    all3d = '--3d' in sys.argv
    if args[:1] == ['historikk']: flaky(); sys.exit(0)
    if args[:1] == ['utenfor']:   # the test scripts in none of the lists (D3, LITE, SOLO, HAND): never run (Ø2 05.11.2026)
        known = set(D3 + LITE + SOLO + HAND)
        print(' '.join(sorted(f[:-3] for f in os.listdir(HERE) if f.endswith('.py') and not f.startswith('_') and f != 'run.py' and f[:-3] not in known))); sys.exit(0)
    if not args or args[0] not in ('changed', 'smoke', 'full'):
        print(__doc__); sys.exit(2)
    if cover_dups():
        print('FEIL: samme fil to ganger i COVER i tests/run.py (den første lista går tapt): ' + ', '.join(cover_dups())); sys.exit(2)
    if args[0] == 'changed':
        files, names = changed_tests()
        print('Endrede filer: ' + (', '.join(files) or 'ingen'))
        if not names and not any(f.startswith(UNIT_SRC) for f in files): print('Ingen tester dekker disse endringene. Ingenting å kjøre.'); sys.exit(0)
    else: names = [a.replace('.py', '') for a in args[1:]] if args[0] == 'smoke' else D3 + LITE
    names = list(dict.fromkeys(names))
    # the unit tests of the core (tests/unit/run.mjs, 29.10.2026): Node only, a few seconds, no build. They run first when the core or
    # the unit tests changed, in every full run, and in smoke when «unit» is named
    unit = args[0] == 'full' or (args[0] == 'changed' and any(f.startswith(UNIT_SRC) for f in files)) or 'unit' in names
    names = [n for n in names if n != 'unit']
    unit_bad = False
    if unit:
        t0 = time.time(); u = subprocess.run(['node', os.path.join(HERE, 'unit', 'run.mjs')], cwd=ROOT, capture_output=True, text=True)
        open(os.path.join(LOGS, 'unit.txt'), 'w').write(u.stdout + u.stderr)
        unit_bad = u.returncode != 0
        print('%-4s %-12s %5.0f s  Node      %s' % ('FEIL' if unit_bad else 'OK', 'unit', time.time() - t0, (u.stdout.strip().splitlines() or [''])[-1]), flush=True)
        for l in u.stdout.splitlines():
            if l.startswith('FEIL'): print('       ' + l[:300])
        if not names: sys.exit(1 if unit_bad else 0)
    missing = [n for n in names if not os.path.exists(os.path.join(HERE, n + '.py'))]
    if missing: print('Finner ikke: ' + ', '.join(missing)); sys.exit(2)
    solo = [n for n in names if n in SOLO]
    heavy = [n for n in names if (n in D3 or n in DRAWS3D or all3d) and n not in solo]
    light = [n for n in names if n not in heavy and n not in solo]
    print('Bygg først: node build.mjs. %d tester: %d uten 3D to om gangen, så %d med 3D alene etter hverandre, og %d som måler tid, alene til slutt. Logger: tests/out/logs/' % (len(names), len(light), len(heavy), len(solo)), flush=True)
    # dist-vec/ once for the tests that need the vec packs: each built it itself, and two building at once broke the build (25.10.2026)
    if any(n in VECB for n in names):
        env = dict(os.environ, KYST_VEC='1', KYST_DIST=os.path.join(ROOT, 'dist-vec'))
        r = subprocess.run(['node', 'build.mjs'], cwd=ROOT, env=env, capture_output=True, text=True)
        print('dist-vec/ bygd én gang for %s: %s' % (', '.join(n for n in names if n in VECB), 'OK' if r.returncode == 0 else 'FEIL ' + r.stderr[-200:]))
        if r.returncode == 0: os.environ['KYST_VEC_BUILT'] = '1'
    t0 = time.time(); res = []
    with ThreadPoolExecutor(2) as ex:
        for r in ex.map(lambda n: run(n, True), light):
            r['beside'] = len(light) > 1; report(r); res.append(r)
    for n in heavy:
        r = run(n, n not in D3 and not all3d); report(r); res.append(r)
    for n in solo:
        r = run(n, not (all3d or n in D3)); report(r); res.append(r)
    bad = (['unit'] if unit_bad else []) + [r['name'] for r in res if r['status'] == 'FEIL']
    les = [r['name'] for r in res if r['status'] == 'LES']
    print('\n%d OK, %d FEIL, %d å lese, på %.0f s.%s%s' % (sum(r['status'] == 'OK' for r in res), len(bad), len(les), time.time() - t0,
          (' Feil i: ' + ', '.join(bad) + '.') if bad else '', (' Les: ' + ', '.join(les) + '.') if les else ''))
    sys.exit(1 if bad else 0)


COVER['supabase/migrations/20261202090000_admin_dash_cache.sql'] = ['sqltest']; COVER['supabase/migrations/20261201150000_nullstill_ren.sql'] = ['sqltest']; COVER['supabase/migrations/20261130150000_bokrevisjon.sql'] = ['sqltest', 'admintest']; COVER['supabase/functions/save-audit/audit.mjs'] = []; COVER['supabase/functions/save-audit/index.ts'] = []; COVER['tests/unit/bokrevisjon.test.mjs'] = []; COVER['tests/unit/nullstill.test.mjs'] = []   # steg 176: the server reads the books of a save
COVER['tests/unit/fraktpris.test.mjs'] = []   # steg 155: freight and tows paid by what is carried
COVER['tests/unit/revisjonsrunde.test.mjs'] = []; COVER['supabase/migrations/20261210200000_save_audit_minutt.sql'] = ['sqltest']   # #511
COVER['supabase/migrations/20261127120000_cheat_worth.sql'] = ['sqltest', 'admintest']; COVER['tests/unit/lagringsverdi.test.mjs'] = []   # HS5b: the check of the kroner on what the company is worth
COVER['supabase/migrations/20261130120000_cheat_shared.sql'] = ['sqltest', 'admintest']   # steg 159: the cap of a row follows the vessel, marked accounts out of the prices, an old game out of the lists
COVER['supabase/migrations/20261129220000_cheat_top.sql'] = ['sqltest']   # steg 158: the leaderboard's ceilings (a landing's value, the company's worth) and the admin told of a new mark
COVER['src/js/ui/10w-fix.js'] = ['korrtest', 'lagringtest']; COVER['tests/korrtest.py'] = ['korrtest']; COVER['supabase/migrations/20261126120000_fixes.sql'] = ['sqltest']; COVER['tests/unit/angrekjop.test.mjs'] = []   # an admin's correction (fixes, 26.11.2026)
# a hop paid for is made when the page comes back from the payment, whatever the save to the account was doing (27.11.2026)
LITE += ['hoppskytest']
for _f in ('src/js/ui/10f-cloud.js', 'src/js/ui/10i-shop.js', 'src/js/ui/10u-hopp.js', 'src/js/ui/11-boot.js', 'tests/hoppskytest.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['hoppskytest']))
# the sign-in lost while the game runs (02.12.2026): told, and the game on the device goes on to the account after signing in again
LITE += ['innloggtest']
for _f in ('src/js/ui/10f-cloud.js', 'src/vendor/authkit.js', 'tests/innloggtest.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['innloggtest']))
LITE += ['skystart']   # (25.12.2026: the sign-in and the account's game asked for beside the map)
LITE += ['skytakt']   # (25.12.2026, K1: the game sent when something has happened, else every five minutes)
LITE += ['push401test']; COVER['tests/push401test.py'] = ['push401test']; COVER['src/js/ui/10g-push.js'] = list(dict.fromkeys(COVER.get('src/js/ui/10g-push.js', []) + ['push401test']))   # (klynge:a9c4e72d: the notifications' plan sent once more when the sign-in failed for a moment)
for _f in ('src/js/ui/10f-cloud.js', 'src/js/ui/02-format-state.js', 'tests/skytakt.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['skytakt']))
for _f in ('src/js/ui/10f-cloud.js', 'src/js/ui/11-boot.js', 'tests/skystart.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['skystart']))
COVER['tests/batkjoptest.py'] = ['batkjoptest']; COVER['src/js/ui/phone/10-fartoy.js'] = COVER.get('src/js/ui/phone/10-fartoy.js', []) + ['batkjoptest']; LITE += ['batkjoptest']   # the boat purchase confirmed (28.11.2026)
COVER['tests/egenandel.py'] = ['egenandel']; COVER['src/js/ui/phone/10-fartoy.js'] += ['egenandel']; COVER['src/js/ui/phone/14-act.js'] = COVER.get('src/js/ui/phone/14-act.js', []) + ['egenandel']; COVER['src/js/core/03-simulation.js'] = COVER.get('src/js/core/03-simulation.js', []) + ['egenandel']; LITE += ['egenandel']   # how much one pays oneself for a boat (Discord 18.12.2026)
for _f in ('tests/baatbytte.py', 'src/js/ui/phone/10-fartoy.js', 'src/js/ui/phone/13c-megler.js', 'src/js/ui/phone/14-act.js', 'src/js/core/03l-room.js'): COVER[_f] = COVER.get(_f, []) + ['baatbytte']   # (14.12.2026: no quota said before the purchase; the right moved to the new boat at a trade-in)
for _f in ('src/js/core/06b-coastports.js', 'src/js/ui/03-map.js', 'src/data/innseiling.json'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['havkart']))
COVER['tests/havkart.py'] = ['havkart']; COVER['tests/unit/havplass.test.mjs'] = COVER.get('tests/unit/havplass.test.mjs', [])
COVER['tests/waketest.py'] = ['waketest']; COVER['src/js/ui/10e-wake.js'] = ['waketest']; LITE += ['waketest']   # the screen kept on (01.12.2026)

COVER['tests/kaiut.py'] = ['kaiut']; COVER['src/js/core/07-harbours.js'] = COVER.get('src/js/core/07-harbours.js', []) + ['kaiut']; LITE += ['kaiut']; VECB += ['kaiut']   # out from a quay in a pocket, Ålesund (01.12.2026; needs dist-vec)

COVER['tests/folk2fall.py'] = ['folk2fall']; COVER['src/js/view3d/18-setup.js'] = COVER.get('src/js/view3d/18-setup.js', []) + ['folk2fall']; D3 += ['folk2fall']   # the people's program falls back (02.12.2026)

# DTM D1 (steg 185, 02.12.2026): the bake of the detail map from Kartverket's terrain model (tools/map/dtm.py), pure Python, no browser.
# On lines of their own for the merges
LITE += ['dtmbake']; COVER['tools/map/dtm.py'] = ['dtmbake']; COVER['tests/dtmbake.py'] = ['dtmbake']
# DTM D2 (steg 186, 02.12.2026): the detail map's packs in the build and the loader. dtmtest (3D, needs the whole coast with the layer:
# release.py, game.py, build): Low and Middle fetch none, High the blocks within 6 km; tests/unit/dtm.test.mjs reads a real pack
D3 += ['dtmtest']; LONG['dtmtest'] = 1800; COVER['tests/dtmtest.py'] = ['dtmtest']; COVER['tests/unit/dtm.test.mjs'] = []; COVER['tests/unit/dtm-85-35.fasit.wasm'] = []
for _f in ('src/js/core/01b-mapdata.js', 'src/js/view3d/04-vec-packs.js', 'tools/map/game.py', 'tools/map/release.py', 'src/pwa/sw.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['dtmtest']))

# DTM D3 (steg 187, 03.12.2026): the detail map's window in 3D (view3d/17-draw.js DTMW, terFS). dtmshot (3D, needs the whole coast with
# the layer): pictures with and without it at Gryllefjord, Kristiansund, Bergen and Hammerfest, the slices, the CPU slowed 4×, a run over a window's edge
D3 += ['dtmshot']; LONG['dtmshot'] = 2400; COVER['tests/dtmshot.py'] = ['dtmshot']
for _f in ('src/js/view3d/17-draw.js', 'src/js/view3d/01-shaders.js', 'src/js/view3d/04-vec-packs.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['dtmshot']))
# Puben 2 P5 (steg 195, 04.12.2026): «Kveldens skrøne» on the wall, a round on everyone and the live quiz on Friday evening, against a
# stand-in for the database (pubmidt, 3D: the wall and the chalkboard are painted in the room); the database's side in sqltest
D3 += ['pubmidt']; COVER['tests/pubmidt.py'] = ['pubmidt']; COVER['supabase/migrations/20261204140000_pub_midtpunkt.sql'] = ['sqltest']
COVER['supabase/migrations/20261205100000_poker_bord.sql'] = ['sqltest', 'pokertest']   # (Puben 2 P4: the table between players; pokertest reads poker_port from it)
COVER['supabase/migrations/20261210010000_poker_bordstakk.sql'] = ['sqltest']   # (table stakes and the check on time at the table between players, 09.12.2026)
for _f in ('src/js/ui/09b-pub.js', 'src/js/ui/09c-pubsoc.js', 'src/js/ui/10h-world.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['pubmidt']))

# S5 (steg 193, 03.12.2026): the wrasse in its own pots, played through near Egersund (needs the whole coast: release.py, game.py, build);
# leppekal.py is the calibration, run by hand. On lines of their own for the merges
LITE += ['leppetest']; COVER['tests/leppetest.py'] = ['leppetest']; COVER['tests/unit/leppefisk.test.mjs'] = []
for _f in ('src/js/core/10-gear.js', 'src/js/core/02-species-gear.js', 'src/js/ui/08-actions.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['leppetest']))
# the wrasse pot's own model and its work in 3D (23.12.2026): lepteine.py, the stacks (vessel3d.js potSpots), the tub of live wrasse
D3 += ['leppe3d']; COVER['tests/leppe3d.py'] = ['leppe3d']; COVER['tools/gear/lepteine.py'] = ['leppe3d']; COVER['src/data/gear-lepteine.b64'] = ['leppe3d']; COVER['tests/leppekal.py'] = []; COVER['tests/unit/leppestabel.test.mjs'] = []
for _f in ('src/js/view3d/10-gear.js', 'src/js/view3d/09-landing-deck.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['leppe3d']))
COVER['src/js/ui/10-gear-ui.js'] = list(dict.fromkeys(COVER.get('src/js/ui/10-gear-ui.js', []) + ['leppetest', 'leppedock']))
LITE += ['endetau']; COVER['tests/endetau.py'] = ['endetau']; COVER['src/js/ui/10-gear-ui.js'] = list(dict.fromkeys(COVER.get('src/js/ui/10-gear-ui.js', []) + ['endetau']))   # (tilbakemelding #1729: the end lines on deep water said on the screen)
COVER['src/js/ui/03d-setmode.js'] = list(dict.fromkeys(COVER.get('src/js/ui/03d-setmode.js', []) + ['leppetest']))   # (the string drawn on the chart)
COVER['tests/mellomsjotest.py'] = ['mellomsjotest']; COVER['src/js/view3d/18-setup.js'] = COVER.get('src/js/view3d/18-setup.js', []) + ['mellomsjotest']; COVER['src/js/view3d/01-shaders.js'] = COVER.get('src/js/view3d/01-shaders.js', []) + ['mellomsjotest']; D3 += ['mellomsjotest']   # the sea on Direct3D starts full, the middle sea and the old level 1 (04.12.2026)
COVER['tests/lagringtest.py'] = ['lagringtest']; COVER['supabase/migrations/20261206120000_lagring_side.sql'] = ['sqltest']; COVER['supabase/migrations/20261208130000_lagring_side_sjekk.sql'] = ['sqltest']   # steg 197: the save between devices fails loudly
D3 += ['sjoflimmer']   # the sea by the shore does not snap between a ripple and a grown sea (WV.Tb eased, Magnus 08.12.2026)
COVER['tests/sjoflimmer.py'] = ['sjoflimmer']; COVER['src/js/view3d/14-sea.js'] = COVER.get('src/js/view3d/14-sea.js', []) + ['sjoflimmer']
# Three tests from the fixes checked before the release (08.12.2026): the order says why fish below its quality did not count (PR #432),
# the first 3D frame builds the six nearest squares of houses (PR #430), a boat a few metres up on land is pulled off by the tap (PR #409).
# Merged after those three PRs. On lines of their own for the merges
LITE += ['ordkvalitet', 'landfast']; D3 += ['chunkstart']
COVER['tests/ordkvalitet.py'] = ['ordkvalitet']; COVER['tests/chunkstart.py'] = ['chunkstart']; COVER['tests/landfast.py'] = ['landfast']
for _f, _t in (('src/js/ui/08-actions.js', 'ordkvalitet'), ('src/js/core/03-simulation.js', 'ordkvalitet'), ('src/js/view3d/24-cinema.js', 'chunkstart'),
               ('src/js/view3d/06-buildings-lights.js', 'chunkstart'), ('src/js/core/05-vessels.js', 'landfast'), ('src/js/ui/03b-route.js', 'landfast')):
    COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + [_t]))
# steg 225 (11.12.2026): the trial of a build where it is served (tools/release/autoprove.py), on a host that is not localhost, where the
# game takes no test flag from the address: the trial stopped every automatic fix on test.detstorebla.no/auto/ for three weeks behind
# Father's letter, and no test ran it. With 3D (the game starts as a player's), so alone; the first screens' files cover it too
D3 += ['autoprovetest']
for _f in ('tools/release/autoprove.py', 'tests/autoprovetest.py', 'src/js/ui/08b-letter.js', 'src/js/ui/08c-start.js', 'src/js/ui/08-actions.js'):
    COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['autoprovetest']))
COVER['tools/release/autosak.py'] = []; COVER['tools/release/patchplukk.py'] = []   # (their own --selftest)
for _f in ('src/js/core/05-vessels.js', 'src/js/ui/02-format-state.js', 'src/js/ui/07-guide.js', 'src/js/ui/04-panels-instruments.js', 'src/js/ui/phone/10-fartoy.js', 'src/js/ui/phone/09-vaer-post-salg-redning.js', 'src/js/ui/05f-turer.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['lasterom']))   # the hold's room: gutted weight and the ice (14.12.2026)

# The Cold Blue (steg 233, 11.12.2026): the English door, the language and the name by the address, the links to the game
LITE += ['spillnavn']; COVER['tests/spillnavn.py'] = ['spillnavn']; COVER['src/js/core/00b-game-site.js'] = ['spillnavn', 'boottest']; COVER['tests/unit/spillnavn.test.mjs'] = []
COVER['src/js/ui/01-i18n.js'] = COVER.get('src/js/ui/01-i18n.js', []) + ['spillnavn']; COVER['src/brand/logo-en.svg'] = ['spillnavn']; COVER['src/pwa/manifest-en.webmanifest'] = ['pwatest']
COVER['src/js/ui/10f-cloud.js'] = COVER.get('src/js/ui/10f-cloud.js', []) + ['spillnavn']; COVER['build.mjs'] = COVER.get('build.mjs', []) + ['spillnavn']
COVER['supabase/migrations/20261211170000_uptime_com.sql'] = ['sqltest']; COVER['tools/brand/logo-assets.mjs'] = []
# 15.12.2026: the cheat filter refined (the bank in the audit, the first hour, the daily sums, the shadow) and «Til avgjørelse» in admin
COVER['supabase/migrations/20261215180000_juks_raffinert.sql'] = ['sqltest', 'admintest']; COVER['tests/unit/juksvurdering.test.mjs'] = []
LITE += ['flaggtest']; COVER['tests/flaggtest.py'] = ['flaggtest']; COVER['supabase/migrations/20261214200000_cb4_felles.sql'] = ['sqltest']   # CB4 (steg 236): the flag on the leaderboard, the filter and the funnel by address
for _f in ('src/js/ui/10h-world.js', 'src/js/ui/phone/05-rigg-innst-admin.js', 'src/js/ui/phone/09-vaer-post-salg-redning.js', 'src/js/ui/phone/14-act.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['flaggtest']))
LITE += ['batnavntest']; COVER['tests/batnavntest.py'] = ['batnavntest']; COVER['supabase/migrations/20261215120000_cb5_batnavn.sql'] = ['sqltest']; COVER['tests/unit/batnavn.test.mjs'] = []   # CB5 (steg 250): the boats' names through the word filter
COVER['tests/unit/tofarget.test.mjs'] = []; COVER['tools/boats/skitt.py'] = []; COVER['tools/boats/qa/clip_skiff59.py'] = []   # BN2 (steg 300): the unit runner takes the first, and the models the tools make have tests of their own
for _f in ('src/js/ui/08-actions.js', 'src/js/ui/10f-cloud.js', 'src/js/ui/phone/14-act.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['batnavntest', 'navntest']))

# the loading screen's bar and hints (O3 of docs/planer/oppstart.md, #519): through the letter and «Start her» to the 3D view
D3 += ['lastebar']
for _f in ('src/js/ui/11-boot.js', 'src/js/core/01b-mapdata.js', 'tests/lastebar.py'):   # (not styles.css: a 3D start for every style tweak)
    COVER[_f] = COVER.get(_f, []) + ['lastebar']

# the time away played in behind the loading screen (O5 of docs/planer/oppstart.md): a tab that slept, and the start
LITE += ['innhenting']
for _f in ('src/js/ui/11-boot.js', 'src/js/ui/08-actions.js', 'src/js/ui/10-rod-acts.js', 'tests/innhenting.py'):
    COVER[_f] = COVER.get(_f, []) + ['innhenting']

# «Kjør dit» while the freight goes aboard stores the departure (issue #777): the real button, a day away, opened again 20 minutes later
LITE += ['kjordit']
for _f in ('src/js/ui/05f-turer.js', 'src/js/ui/08-actions.js', 'src/js/core/05-vessels.js', 'tests/kjordit.py'):
    COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['kjordit']))
LITE += ['fraktavbrutt']   # the freight mission given up while it goes aboard: its departure and loading job go (issue #829, 18.12.2026)
for _f in ('src/js/ui/05f-turer.js', 'src/js/core/09g-turer.js', 'tests/fraktavbrutt.py'):
    COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['fraktavbrutt']))

# the 3D view waits for the near models only (O0 of docs/planer/oppstart.md): the far boats' models held back, the fleet's box, the showroom
D3 += ['modellnaer']
for _f in ('src/js/ui/11-boot.js', 'src/js/view3d/20-trawl-seine.js', 'src/js/view3d/24-cinema.js', 'src/js/view3d/25-controls.js', 'tests/modellnaer.py'):
    COVER[_f] = COVER.get(_f, []) + ['modellnaer']

# where the 3D view's start goes (O6 of docs/planer/oppstart.md): first3d's t3d, every stage, adding up to wait_s
D3 += ['maal3d']
for _f in ('src/js/view3d/18-setup.js', 'src/js/view3d/25-controls.js', 'src/js/ui/11-boot.js', 'tests/maal3d.py'):
    COVER[_f] = COVER.get(_f, []) + ['maal3d']

# the gear work's progress on a phone: the bar in the status strip and the work before a yellow warning on line 3 (Discord 14.12.2026)
LITE += ['framdrift']; COVER['tests/framdrift.py'] = ['framdrift']; COVER['tests/unit/framdrift.test.mjs'] = []
LITE += ['haillrate']; COVER['tests/haillrate.py'] = ['haillrate']; COVER['src/js/ui/05j-catchfeed.js'] = list(dict.fromkeys(COVER.get('src/js/ui/05j-catchfeed.js', []) + ['haillrate']))   # (tilbakemelding #1606: the kilos an hour start over with a haill)
LITE += ['autoqtest']; COVER['tests/autoqtest.py'] = ['autoqtest']; COVER['src/js/view3d/00-head.js'] = COVER['src/js/view3d/00-head.js'] + ['autoqtest']
for _f in ('src/js/view3d/18-setup.js', 'src/js/view3d/25-controls.js', 'src/js/ui/10-rod-acts.js', 'src/js/ui/phone/06-render.js', 'src/js/ui/phone/05-rigg-innst-admin.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['autoqtest']))   # auto aims at 60 frames a second (view3d/00-head.js aqTrial, 16.12.2026)
for _f in ('src/js/ui/04-panels-instruments.js', 'src/js/core/10-gear.js', 'src/styles.css'):
    COVER[_f] = COVER.get(_f, []) + ['framdrift']

# the camera's left and right reversed, for the mouse and a finger apart (#501, 14.12.2026)
D3 += ['kamerasnudd']
for _f in ('src/js/ui/08-actions.js', 'src/js/view3d/25-controls.js', 'src/js/ui/09b-pub.js', 'src/js/ui/09c-naust3d.js', 'src/js/ui/phone/05-rigg-innst-admin.js', 'src/js/ui/phone/14-act.js', 'tests/kamerasnudd.py'):
    COVER[_f] = COVER.get(_f, []) + ['kamerasnudd']

# the bottom trawl (steg 32a, 23.12.2026): a tow with the game closed, the line in the chart, its save, and the spares in the gear shop; the
# tow, the rules and the catch themselves are in tests/unit/trawltow.test.mjs and trawl.test.mjs
LITE += ['traltest']; COVER['tests/traltest.py'] = ['traltest']; COVER['src/js/core/10f-trawl.js'] = ['boottest', 'rulestest', 'traltest']; COVER['src/js/ui/03i-trawl.js'] = ['boottest', 'traltest']
COVER['src/data/tral.json'] = ['boottest', 'traltest']; COVER['supabase/migrations/20261223180000_tral_35.sql'] = ['sqltest']
UNIT_SRC = UNIT_SRC + ('src/data/tral.json',)

# three boats made for certain species (steg 272, 22.12.2026): the models, their side pictures and the types the server knows
for _f in ('teinekat', 'juksebat', 'garnsjark'):
    COVER['src/data/boat-%s.b64' % _f] = ['vessel3d', 'vesseltest', 'walktest', 'brotest', 'lanterntest', 'regmarktest', 'maletest']; COVER['src/data/boat-%s-side.b64' % _f] = ['vesseltest']
COVER['supabase/migrations/20261222141500_nye_bater.sql'] = ['sqltest']
D3 += ['heng3d']; COVER['tests/heng3d.py'] = ['heng3d']; COVER['src/js/view3d/16-motion.js'] += ['heng3d']   # (22.12.2026: a frame of a second made the bow slam a boat lying still)
D3 += ['hengbygg']; COVER['tests/hengbygg.py'] = ['hengbygg']   # (24.12.2026, klynge:38184905: the 3D view built in bits, the page never still for 2.5 s)
for _f in ('18-setup.js', '06-buildings-lights.js'): COVER['src/js/view3d/' + _f] = COVER.get('src/js/view3d/' + _f, []) + ['hengbygg']
LITE += ['artsbater']; COVER['tests/artsbater.py'] = ['artsbater']; COVER['src/js/core/02-species-gear.js'] = COVER.get('src/js/core/02-species-gear.js', []) + ['artsbater']
# DY2 (steg 288, 23.12.2026): the chart's own depths round the harbours, the same for depthF, depthNav, Autonav (and its worker) and the 3D
# view's ground with #dybde2, and nothing changed or fetched without it. No picture is drawn; needs the whole coast (release.py, game.py, build)
LITE += ['dybde2test']; COVER['tests/dybde2test.py'] = ['dybde2test']; COVER['tests/unit/dybdefin.test.mjs'] = []
for _f in ('src/js/core/01b-mapdata.js', 'src/js/core/07-harbours.js', 'src/js/core/17-farbar.js', 'src/js/view3d/02-mesh-terrain.js', 'src/js/view3d/03-berths-naust.js', 'tools/map/game.py', 'tools/map/release.py'):
    COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['dybde2test']))
LITE += ['snurrevadtest']; COVER['tests/snurrevadtest.py'] = ['snurrevadtest']   # (steg 279, 23.12.2026: a cast with the game closed, and its save; the numbers are in tests/unit/snurrevad.test.mjs)
COVER['src/js/core/10g-snurrevad.js'] = ['boottest', 'rulestest', 'snurrevadtest']
# The coast's law (steg 343): which rulebook is in force, asked by every rule function; the unit test holds it with a coast made for it
COVER['src/js/core/01f-land.js'] = ['boottest', 'rulestest', 'trip2']
# the chart's names in a pack of their own, read by the search in the chart plotter (issue #1082)
for _f in ('src/js/ui/03f-search.js', 'tools/map/navnpakke.mjs', 'build.mjs', 'tests/navnsok.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['navnsok']))
# (25.12.2026, from the ocean fleet's session, #1021: the mooring's bollards and the bunker quay of a harbour found after the start, and the fleet's own model scripts)
for _f in ('05-quays-breakwaters.js', '11-bunker.js'): COVER['src/js/view3d/' + _f] = COVER.get('src/js/view3d/' + _f, []) + ['moortest']
# Kystmegleren and Kvote → Marked: 20 listings and «Vis flere», and no page drawn again for an answer that changed nothing (issue #1083)
for _f in ('src/js/ui/10s-broker.js', 'src/js/ui/10t-kvotemarked.js', 'src/js/ui/phone/13c-megler.js', 'src/js/ui/phone/04b-kvotemarked.js', 'tests/meglerside.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['meglerside']))
for _f, _t in (('havkit.py', ['h3dshot', 'deckshot']), ('tral60.py', ['h3dshot', 'tral3d']), ('not75.py', ['h3dshot', 'tral3d'])): COVER['tools/boats/' + _f] = COVER.get('tools/boats/' + _f, []) + _t
# the leaderboard a long way down: at most 500 rows, the rows further down fetched again with the first page, drawn again only on a change (issue #1084)
for _f in ('src/js/ui/10h-world.js', 'src/js/ui/phone/09-vaer-post-salg-redning.js', 'tests/toppliste.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['toppliste']))
D3 += ['npcminne']; COVER['tests/npcminne.py'] = ['npcminne']; COVER['src/js/view3d/20-trawl-seine.js'] = COVER.get('src/js/view3d/20-trawl-seine.js', []) + ['npcminne']   # (25.12.2026, klynge:161ab007: the other boats' models leave the page's memory once the GPU has them)
D3 += ['egneoyne']; LONG['egneoyne'] = 900; COVER['tests/egneoyne.py'] = ['egneoyne']   # (steg 299, FP1: your own eyes on deck, the third stop of the camera button, only with the Admin app's switch)
for _f in ('src/js/ui/10zb-egneoyne.js', 'src/js/view3d/24-cinema.js', 'src/js/view3d/25-controls.js', 'src/js/ui/05b-work.js'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['egneoyne']))
# (29.12.2026, steg 320: the harbour buildings' surfaces, and their near models fetched when one is near)
D3 += ['byggflatetest']
for _f in ('src/js/view3d/07b-byggflater.js', 'src/js/view3d/07-harbour-unit.js', 'src/js/ui/11-boot.js', 'src/data/flater.b64', 'src/data/bygg.b64', 'tools/harbour/flater.py', 'tools/harbour/byggkit.py', 'tests/byggflatetest.py'):
  COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['byggflatetest']))
# (29.12.2026, steg 322: the shadows; steg 321 and 329: the naust and the pub as pictures round the player)
D3 += ['skyggetest']
for _f in ('src/js/view3d/17j-skygger.js', 'src/js/view3d/01-shaders.js', 'src/js/view3d/24-cinema.js', 'tests/skyggetest.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['skyggetest']))
# (the device's own trial of the surfaces, the shadows and the mirror)
D3 += ['provetest']
for _f in ('src/js/view3d/17j-skygger.js', 'src/js/view3d/17l-speil.js', 'src/js/view3d/07b-byggflater.js', 'tests/provetest.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['provetest']))
# (steg 330, 331 and 333: the village's houses, the life in the harbour and the mirror in the sea)
D3 += ['havnelivtest']; LONG['havnelivtest'] = 900
for _f in ('src/js/view3d/17k-havneliv.js', 'src/js/view3d/17l-speil.js', 'src/js/view3d/06-buildings-lights.js', 'src/js/view3d/17c-trees.js', 'tests/havnelivtest.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['havnelivtest']))
# (steg 323-326: the buildings' scripts; what they make is src/data/, which has its tests, and the two kinds of yard)
for _f in ('byggdel', 'mottak', 'verft', 'rom', 'naustrom', 'romlagre', 'pubrom', 'pubark', 'kaiting'): COVER['tools/harbour/%s.py' % _f] = []
for _f in ('src/data/harbour-unit-v.b64', 'src/data/harbour-unit-w.b64', 'src/data/harbour-unit-y.b64', 'src/js/view3d/16-motion.js', 'tests/yardtest.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['yardtest']))
# (steg 327 and 328: the three shops along the coast, Finnsnes' own and the four rorbuer)
for _f in ('src/data/harbour-unit-s.b64', 'src/data/harbour-unit-t.b64', 'src/data/harbour-unit-u.b64', 'src/data/harbour-shop.b64'): COVER[_f] = ['unittest', 'byggflatetest', 'signtest']
for _f in ('src/data/harbour-rorbu.b64', 'src/data/harbour-rorbu-d.b64', 'src/data/harbour-rorbu-g.b64', 'src/data/harbour-rorbu-h.b64'): COVER[_f] = ['unittest', 'byggflatetest', 'sitetest']
for _f in ('butikker', 'rorbuer', 'lagrang'): COVER['tools/harbour/%s.py' % _f] = []
# (steg 332: the painted steel of the ships, a program of its own in the model program's place)
D3 += ['staaltest']; LONG['staaltest'] = 1200
for _f in ('src/js/view3d/12b-staal.js', 'src/js/view3d/12-skiff.js', 'src/js/view3d/20-trawl-seine.js', 'tests/staaltest.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['staaltest']))
# (tilbakemelding #1682: never more people drawn in an open boat than there are aboard)
D3 += ['skiffolk']
for _f in ('src/js/view3d/24-cinema.js', 'src/js/view3d/09-landing-deck.js', 'src/js/view3d/13-instruments.js', 'src/js/view3d/12-skiff.js', 'src/js/core/09i-look.js', 'tests/skiffolk.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['skiffolk']))
D3 += ['rombilder']
# (four tests of the same two rooms that were in no list: «changed» and the nightly never ran them, and by name they ran without 3D, where the rooms do not open)
D3 += ['naustgltap', 'pubgltap', 'pubdpr', 'pubheng']; COVER['src/js/ui/09c-naust3d.js'] = COVER.get('src/js/ui/09c-naust3d.js', []) + ['naustgltap']; COVER['src/js/ui/09b-pub.js'] = COVER.get('src/js/ui/09b-pub.js', []) + ['pubgltap', 'pubdpr', 'pubheng']
for _f in ('src/js/ui/09a-rom.js', 'src/js/ui/09b-pub.js', 'src/js/ui/09c-naust3d.js', 'src/js/core/07c-naust.js', 'tests/rombilder.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['rombilder']))
LITE += ['verftlengde']   # (steg 326: the small yard's 21 m on every way to it)
for _f in ('src/js/core/09k-market.js', 'src/js/core/06c-steder.js', 'src/js/core/16-helm.js', 'src/js/ui/phone/13c-megler.js', 'src/js/ui/10c-dock.js', 'tests/verftlengde.py'): COVER[_f] = COVER.get(_f, []) + ['verftlengde']
LITE += ['lastverdi']; COVER['tests/lastverdi.py'] = ['lastverdi']   # (tilbakemelding #2038: in no list, so the nightly never ran it)
D3 += ['pubattr']; COVER['src/js/ui/09b-pub.js'] = COVER.get('src/js/ui/09b-pub.js', []) + ['pubattr']; COVER['tests/pubattr.py'] = ['pubattr']   # (tilbakemelding #1802: in no list either)
D3 += ['romminne']   # (klynge:161ab007, 29.12.2026: it came in no list too, and by name it was red without 3D)
for _f in ('src/js/ui/09a-rom.js', 'src/js/ui/09b-pub.js', 'src/js/ui/09c-naust3d.js', 'tests/romminne.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['romminne']))
D3 += ['pubchatstille']   # the pub's chat writes only on a change (issue #1085)
# an answer in the background that changes nothing writes nothing in the phone (PHONE.renderQuiet; issue #1085)
for _f in ('src/js/ui/phone/06-render.js', 'src/js/ui/phone/14-act.js', 'src/js/ui/10x-lag.js', 'src/js/ui/10k-friends.js', 'tests/stilletegning.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['stilletegning']))
for _f in ('src/js/ui/09b-pub.js', 'tests/pubchatstille.py'): COVER[_f] = list(dict.fromkeys(COVER.get(_f, []) + ['pubchatstille']))

# a save this version cannot open, and the other players on another coast (steg 345)
LITE += ['kystlagringtest']
for _f in ('src/js/core/01f-land.js', 'src/js/core/03-simulation.js', 'src/js/core/09k-market.js', 'src/js/ui/02-format-state.js', 'src/js/ui/10f-cloud.js', 'src/js/ui/10s-broker.js', 'src/js/ui/11-boot.js', 'tests/kystlagringtest.py'):
    COVER[_f] = COVER.get(_f, []) + ['kystlagringtest']

# (last in the file, steg 225, 11.12.2026: it stood above the lines from «S5» on, so run as a script the tests registered below it
# (leppetest, ordkvalitet, landfast, chunkstart) were in no list and covered no file: «changed» and «all» never ran them, and chunkstart,
# named, ran without 3D. Imported (tools/regresjon/) they were there all along)
if __name__ == '__main__':
    main()
