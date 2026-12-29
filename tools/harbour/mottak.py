"""The six fish plants (steg 323-325, 29.12.2026, docs/planer/bygg-2.md B2-B4; Jonas: «Alt som skal bygges må være av en høy grad av realisme og
gjennkjennbarhet»). Each is a quay with its buildings, ice, bunkers and what stands about, made after photographs of the coast's plants:

    d  the small old one     a white two-storey house of standing boards with its gable to the sea, a low red shed and a small red gabled one beside
                             it, a quay on timber piles with tyres on chains, a boarded ice house on legs
    e  the small new one     a dark steel hall, containers for office, stores and ice, a concrete quay
    b  the middling old one  three «brygger» side by side with their gables to the sea, red, white and ochre, a loft door over a loft door and a
                             hoist beam on each, a pile quay
    a  the middling new one  a hall in light panels on a dark plinth, offices with bands of glass, a quay of sheet piling
    f  the fillet factory    the 1960s: rendered concrete, two floors with long bands of windows, a stair tower, a chimney, sheet-clad annexes
    c  the big one           a tall hall with a cold store over it, two silos, pipes and cooling, glazed offices, a quay of sheet piling

What the game holds on to stands where it does in every one, as in kaimottak.py, whose crane, forklift and chute they use: the crane, the drop
spot, the forklift's way, the door's middle (its width and height are each look's own), the chute's axis, the pump, the bollards, the lamps.

    pip install bpy==4.5.4
    python3.11 tools/harbour/mottak.py <look>            -> src/data/harbour-unit(-look).b64, renders in tools/harbour/out/
    python3.11 tools/harbour/mottak.py <look> se [shot ...]   -> only the renders to look at
    python3.11 tools/harbour/mottak.py <look> fast       -> without the renders

Frame here: x along the quay face (y = 0, the middle x = 0), y inland, z up from mean sea level; the game's is x, z, -y."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'boats')]
import bpy, bmesh
from bpyutil import *
from byggkit import mesh_arrays, write_glb, fjern, flater   # noqa: the surfaces (tools/harbour/flater.py) in the export
import bpyutil
import kaimottak as K
import byggdel as D
from byggdel import Vegg, flat, karm, staaende, liggende, staal, element, vindu, dor, lampe, rist, skap, ror, takflate, saltak, renna, nedlop, pipe, front_pel, front_spunt, stige, planker
from kaiting import smooth, hash1, rings, tau, heng, blaase, kveil, garnhaug, kasse, kar, tonne, dekkr, teine, tang, pall

LOOK = next((a for a in sys.argv[1:] if a in tuple('abcdef')), 'd'); OUT = K.OUT
Q, HL, DEPTH, BOT, KERB = K.QTOP, K.HL, K.DEPTH, K.WALL_BOT, K.KERB
DX, DY = K.DOOR; SX, SY = K.SILO; CZ = K.CHUTE_Z; C = {}
# each look: its file, its door (width, height), its crane and forklift, its tank, and what colour the band on the silo and the small steel has
LOOKS = {
    'd': dict(name='Kai på peler med lite, gammelt fiskebruk', door=(3.6, 3.5), crane=(0.16, 0.30, 0.48), truck=(0.90, 0.62, 0.10), tank=(0.62, 0.64, 0.60), band=(0.60, 0.13, 0.10), trim=(0.88, 0.88, 0.84), dcol=(0.86, 0.86, 0.82)),
    'e': dict(name='Kai med lite, nytt fiskemottak', door=(4.0, 4.2), crane=(0.93, 0.47, 0.07), truck=(0.86, 0.36, 0.07), tank=(0.86, 0.87, 0.86), band=(0.10, 0.22, 0.34), trim=(0.88, 0.89, 0.89), dcol=(0.86, 0.87, 0.88)),
    'b': dict(name='Kai på peler med rekke av gamle brygger', door=(3.8, 3.7), crane=(0.20, 0.36, 0.24), truck=(0.93, 0.66, 0.10), tank=(0.30, 0.42, 0.33), band=(0.62, 0.14, 0.10), trim=(0.90, 0.90, 0.86), dcol=(0.88, 0.87, 0.82)),
    'a': dict(name='Kai med fiskemottak, is og bunkers', door=(4.4, 4.8), crane=(0.92, 0.66, 0.08), truck=(0.82, 0.22, 0.10), tank=(0.88, 0.88, 0.86), band=(0.10, 0.20, 0.36), trim=(0.11, 0.17, 0.27), dcol=(0.80, 0.82, 0.84)),
    'f': dict(name='Kai med filetfabrikk fra 1960-årene', door=(4.4, 4.4), crane=(0.72, 0.18, 0.12), truck=(0.88, 0.60, 0.08), tank=(0.80, 0.80, 0.76), band=(0.12, 0.30, 0.44), trim=(0.20, 0.33, 0.42), dcol=(0.74, 0.77, 0.78)),
    'c': dict(name='Kai med stort fiskeindustrianlegg, fryselager, is og bunkers', door=(4.4, 4.8), crane=(0.94, 0.50, 0.08), truck=(0.94, 0.68, 0.10), tank=(0.90, 0.91, 0.90), band=(0.05, 0.36, 0.38), trim=(0.16, 0.18, 0.20), dcol=(0.86, 0.87, 0.88))}
L = LOOKS[LOOK]; DW, DH = L['door']; FILE = 'harbour-unit' + ('' if LOOK == 'a' else '-' + LOOK)


# ---------- the colours: a name of its own for each, with its surface (flater.py) and how worn it is ----------
# walls of ribs, folds and battens: every corner of them lies in a fold (byggkit.py mesh_arrays aomin)
PROFIL = ('staal', 'element', 'cont', 'fryse', 'annex', 'list', 'spunt', 'puss', 'kar', 'kasse', 'blikk')
def m(key, rgb, gloss=0.2, fl=None, wear=0.0, zone=0, **kw):
    if key not in C: C[key] = mat(key, rgb, gloss, zone=zone, **kw); C[key]['aomin'] = 0.84 if key.startswith(PROFIL) else 0.5
    if fl: flater(fl, wear, key)
    return C[key]
def toner(key, rgb, n, spread, gloss, fl, wear, rr=random.Random(4)):
    """n near shades of one colour, for boards that have not faded alike"""
    out = []
    for k in range(n): f = 1 + rr.uniform(-spread, spread); g = rr.uniform(-spread, spread) * 0.35; out.append(m('%s%d' % (key, k), tuple(max(0, min(1, c * f * (1 + g * (i - 1)))) for i, c in enumerate(rgb)), gloss, fl, max(0, wear + rr.uniform(-0.5, 0.7) * wear))); out[-1]['aomin'] = 0.84
    return out

def farger():
    K.VAR = 'a'; K.OVR['a'] = {'crane': (L['crane'], 0.45), 'truck': (L['truck'], 0.45), 'tank': (L['tank'], 0.4), 'trim': (L['trim'], 0.3), 'band': (L['band'], 0.4), 'door': (L['dcol'], 0.35), 'silo': ((0.80, 0.82, 0.83), 0.5)}
    K.colours(); C['band'] = K.C['band']; C['trimmen'] = K.C['trim']
    for k, q in K.C.items(): q['aomin'] = 0.75 if k in ('tank', 'silo', 'door', 'band', 'trim') else 0.5
    m('hvit', (0.90, 0.90, 0.87), 0.3); m('hvitk', (0.90, 0.90, 0.86), 0.22, 'malt', 0.05); m('ramme', (0.93, 0.93, 0.90), 0.3); m('ruteglass', (0.07, 0.09, 0.11), 0.95); C['glass'] = C['ruteglass']
    m('inne', (0.10, 0.10, 0.10), 0.05); m('mork', (0.055, 0.06, 0.06), 0.05); m('gardin', (0.72, 0.71, 0.66), 0.05); m('svart', (0.09, 0.09, 0.10), 0.25); m('gummi', (0.065, 0.065, 0.07), 0.2); m('sokkelgraa', (0.50, 0.50, 0.48), 0.1, 'betong', 0.12)
    m('galv', (0.58, 0.60, 0.61), 0.4, 'jern', 0.02); m('galvd', (0.42, 0.44, 0.45), 0.35, 'jern', 0.10); m('rustj', (0.36, 0.22, 0.15), 0.15, 'jern', 0.55); m('lampe', (1.0, 0.95, 0.82), 0.8, emit=0.6); m('gul', (0.86, 0.67, 0.12), 0.25); m('rodt', (0.70, 0.12, 0.09), 0.4); m('orange', (0.90, 0.36, 0.07), 0.4); m('groennp', (0.16, 0.36, 0.24), 0.35)
    m('bet', (0.60, 0.59, 0.56), 0.12, 'betong', 0.05); m('betl', (0.67, 0.66, 0.63), 0.12, 'betong', 0.03); m('betv', (0.40, 0.40, 0.37), 0.3, 'betong', 0.30); m('tang_', (0.23, 0.24, 0.13), 0.35, 'begrodd', 0.5); m('dyp', (0.15, 0.17, 0.14), 0.3, 'begrodd', 0.5); m('asf', (0.34, 0.345, 0.35), 0.1, 'asfalt', 0.03); m('grus', (0.44, 0.43, 0.40), 0.05, 'grus', 0.0)
    m('steinm', (0.42, 0.41, 0.39), 0.1, 'stein', 0.05); m('steinv', (0.24, 0.24, 0.21), 0.25, 'stein', 0.02); m('pel', (0.30, 0.265, 0.22), 0.12, 'tre', 0.0); m('pelv', (0.17, 0.155, 0.13), 0.3, 'tre', 0.0); m('pelr', (0.43, 0.42, 0.37), 0.15, 'begrodd', 0.25); m('bjelke', (0.27, 0.245, 0.215), 0.12, 'tre', 0.0)
    m('karb', (0.17, 0.36, 0.62), 0.3); m('karg', (0.60, 0.62, 0.63), 0.3); m('karo', (0.80, 0.36, 0.10), 0.3); m('karh', (0.82, 0.83, 0.81), 0.3); m('kasseb', (0.16, 0.34, 0.60), 0.3); m('kasseg', (0.56, 0.58, 0.57), 0.3); m('kasser', (0.62, 0.16, 0.12), 0.3); m('paller', (0.60, 0.50, 0.36), 0.08, 'tre', 0.0); m('trev', (0.52, 0.45, 0.36), 0.08, 'tre', 0.0)
    m('garn', (0.10, 0.22, 0.18), 0.08); m('garnb', (0.12, 0.17, 0.30), 0.08); m('tau_', (0.60, 0.55, 0.42), 0.08); m('taub', (0.14, 0.30, 0.42), 0.12); m('flott', (0.86, 0.84, 0.74), 0.25); m('blaaseo', (0.93, 0.38, 0.08), 0.4); m('blaasep', (0.86, 0.30, 0.38), 0.4); m('blaaset', (0.10, 0.12, 0.25), 0.35); m('tonne_', (0.50, 0.38, 0.25), 0.12, 'tre', 0.0); m('tonnej', (0.22, 0.18, 0.15), 0.2)
    m('fat', (0.12, 0.26, 0.42), 0.35, 'jern', 0.12); m('contr', (0.47, 0.17, 0.11), 0.25, 'blikk', 0.06); m('contb', (0.13, 0.27, 0.42), 0.25, 'blikk', 0.04); m('conth', (0.84, 0.85, 0.84), 0.3, 'blikk', 0.02); m('dekk_', (0.05, 0.05, 0.055), 0.15)


# ---------- the weather on it: what Acc.done lays over the colours ----------
def bolger(p, k): return 0.5 + 0.25 * math.sin(0.31 * k * p.x + 1.3 * math.sin(0.23 * p.y * k)) + 0.25 * math.sin(0.53 * k * p.y + 1.7 * math.sin(0.19 * k * p.x + 2.0))
def dekkvaer(p, mt, n):
    """the deck: dark where the machines go and where fish is washed off, pale along the walls, wet by the edge"""
    if n.z < 0.8: return None
    g = bolger(p, 1.0); h = bolger(p, 3.1); f = 0.86 + 0.20 * g + 0.10 * (h - 0.5)
    way = max(0.0, 1 - abs(math.hypot(p.x + 10.5, p.y - 7.1) - 2.5) / 1.2) if p.x < -8 and p.y < 10 else max(0.0, 1 - abs(p.y - 4.6) / 1.4) * (1 if -14 < p.x < 6 else 0.4); f *= 1 - 0.16 * way
    f *= 0.80 + 0.20 * smooth((p.y - 0.4) / 1.6); return (f, f * 0.995, f * 0.98)
def sidevaer(p, mt, n):
    """the quay's own walls: streaks under the deck's edge, dark to the water"""
    if mt.name[:3] not in ('bet', 'ste', 'spu'): return None
    q = hash1(int(p.x * 1.7 + 200), int(p.y * 1.7 + 200)); f = 0.84 + 0.22 * q; f *= 0.82 + 0.18 * smooth((Q - p.z) / 1.0); return (f, f * 0.99, f * 0.95)
def veggvaer(zb, zt, damp=0.72, lys=1.05, under=0.80, seed=1, brun=0.10):
    """a wall seen from the quay: the splash and the green at its foot, runs of dirt down it, shade under the eaves"""
    def t(p, mt, n):
        if abs(n.z) > 0.7: return None
        s = p.x + p.y; q = hash1(int(s * 2.3 + 900), seed); q2 = hash1(int(s * 0.7 + 300), int(p.z * 0.8 + 50), seed + 3); h = p.z - zb; k = smooth(h / (0.35 + 0.8 * q)); run = q ** 3 * smooth((zt - p.z) / 1.0) * 0.12
        f = (damp + (lys - damp) * k) * (0.95 + 0.09 * q2) * (1 - run) * (under + (1 - under) * smooth((zt - p.z) / 0.7)); g = 1 - k; return (f * (1 - 0.06 * g), f * (1 - 0.02 * g - brun * run), f * (1 - 0.12 * g - brun * 1.8 * run))
    return t
def takvaer(z0, z1, seed=5, moss=0.35, base=0.92):
    def t(p, mt, n):
        if n.z < 0.15: return None
        q = hash1(int(p.x * 0.9 + 400), int(p.y * 0.9 + 400), seed); f = base * (0.86 + 0.18 * smooth((p.z - z0) / max(0.5, z1 - z0))) * (0.92 + 0.16 * q); g = moss * smooth((0.55 + 0.35 * math.sin(p.x * 0.8 + 1.4 * math.sin(p.y * 0.6)) - 0.5 * (p.z - z0) / max(0.5, z1 - z0) - 0.25) / 0.4); return (f * (1 - 0.18 * g), f * (1 + 0.10 * g), f * (1 - 0.32 * g))
    return t


class Sett:
    """what is being built: the objects, the glass, the boxes the camera stays out of"""
    def __init__(self): self.o = []; self.Gl = Acc('ruter'); self.sol = []; self.T = Acc('ting')
    def ut(self, A, tint=None, angle=35):
        o = A.done(angle, tint)
        if o and 'tell' in sys.argv: print('  %-10s %6d' % (A.name, sum(len(p.vertices) - 2 for p in o.data.polygons)))
        if o: self.o.append(o)
    def boks(self, x0, x1, y0, y1, z0, z1): self.sol.append([round((x0 + x1) / 2, 2), round(-(y0 + y1) / 2, 2), round(x1 - x0, 2), round(y1 - y0, 2), round(z0, 2), round(z1, 2)])
S = None
def tekst(s, size, mt, p, rot=(math.pi / 2, 0, 0), ext=0.0):
    o = K.text_obj('tekst', s, size, mt, ext, 2); K.place(o, p, rot); S.o.append(o)


# ---------- the quay ----------
STIGER = (-20.0, 8.0)
def golv(A, x0, x1, y0, y1, z, mt, st=2.0):
    nx, ny = max(1, round((x1 - x0) / st)), max(1, round((y1 - y0) / st)); X = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]; Y = [y0 + (y1 - y0) * j / ny for j in range(ny + 1)]
    for i in range(nx):
        for j in range(ny): c = V(((X[i] + X[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2, z)); A.poly([(X[i], Y[j], z), (X[i + 1], Y[j], z), (X[i + 1], Y[j + 1], z), (X[i], Y[j + 1], z)], mt(c) if callable(mt) else mt, (0, 0, 1))

def puller(A, x):
    """a bollard: cast iron, black, worn bright where the ropes run"""
    y = 0.5; rings(A, [[(x + math.cos(a) * r, y + math.sin(a) * r, Q + 0.1 + h) for a in [2 * math.pi * j / 10 for j in range(10)]] for r, h in ((0.24, 0.0), (0.24, 0.05), (0.13, 0.09), (0.115, 0.30), (0.17, 0.38), (0.19, 0.44), (0.12, 0.49))], lambda i, j: C['svart'] if i != 3 else C['galvd'])

def fortoyd(A, x, rr, s=1):
    """what is left on a bollard on a quay in use: an old line in turns round it, its end thrown down in a heap, a bight hanging over the edge"""
    y = 0.5; t = C['tau_'] if rr.random() < 0.6 else C['taub']; [atorus(A, (x, y, Q + 0.24 + 0.055 * k), (0.05 * (k - 1), 0.04, 1), 0.155 + 0.012 * (k == 1), 0.026, lambda a: t, 14, 5) for k in range(3)]
    tau(A, [(x + s * 0.16, y + 0.05, Q + 0.3), (x + s * 0.42, y + 0.24, Q + 0.1), (x + s * 0.78, y + 0.5, Q + 0.03), (x + s * 1.05, y + 0.75, Q + 0.03)], 0.026, t, 5); kveil(A, (x + s * 1.3, y + 0.95, Q), 0.34, t, 4, 0.026, rr, 2)
    if rr.random() < 0.7: tau(A, [(x - s * 0.1, y - 0.12, Q + 0.29), (x - s * 0.2, 0.05, Q + 0.21), (x - s * 0.24, -0.3, Q + 0.04), (x - s * 0.1, -0.33, Q - 0.85), (x + s * 0.25, -0.33, Q - 1.15), (x + s * 0.55, -0.33, Q - 0.7), (x + s * 0.62, -0.28, Q + 0.06), (x + s * 0.55, 0.15, Q + 0.22)], 0.024, t, 5)

def vasskant(z, k, n, zt):
    """the weed and the wet end in a line that wavers along the wall, but at its ends, where the next wall takes over"""
    return z if z in (BOT, zt) or n < 3 else z + (0.05 * math.sin(k * 0.62 + z) + 0.05 * math.sin(k * 0.27 + 3 * z) + 0.025 * math.sin(k * 2.3)) * min(1, k, n - k)

def kai(front, dekke, fine):
    """the quay: its front (pel: piles, spunt: sheet piling, bet: concrete), its deck (tre: planks with gravel behind, asf, bet), the other sides"""
    A = Acc('kai'); W = Acc('kaivegg'); E = HL + 0.4; B = DEPTH + 0.4; rr = random.Random(7)
    side = (C['steinv'], C['steinv'], C['steinm']) if front == 'pel' else (C['dyp'], C['tang_'], C['bet'])
    for a, b, n in (((-E, B), (-E, 0), (-1, 0, 0)), ((E, 0), (E, B), (1, 0, 0)), ((E, B), (-E, B), (0, 1, 0))) + ((((-E, 0), (E, 0), (0, -1, 0)),) if front == 'bet' or not fine else ()):
        w = Vegg(a, b); nn = round(w.L / (0.8 if n[1] < 0 else 2.0)) if fine else 1; zt = Q - (0.1 if front == 'pel' and not fine else 0.9 if n[1] < 0 else 0.55)
        for z0, z1, mt in ((BOT, -1.6, side[0]), (-1.6, 0.6, side[1]), (0.6, zt, side[2])):
            for k in range(nn): W.poly([w.P(w.L * k / nn, vasskant(z0, k, nn, zt)), w.P(w.L * (k + 1) / nn, vasskant(z0, k + 1, nn, zt)), w.P(w.L * (k + 1) / nn, vasskant(z1, k + 1, nn, zt)), w.P(w.L * k / nn, vasskant(z1, k, nn, zt))], mt, n)
    if not fine:
        abox(A, -E, E, 0, KERB, Q - 0.6, Q + 0.12, C['bjelke'] if front == 'pel' else C['betl']); golv(A, -E, E, KERB, B, Q, lambda c: (C['trev'] if front == 'pel' and c.y < 9.6 else C['asf'] if dekke == 'asf' else C['grus'] if dekke == 'tre' else C['bet']), 9.0); S.ut(A); S.ut(W); return
    # the edges at the sides and the back
    for x0, x1, y0, y1 in ((-E, -HL, KERB, B), (HL, E, KERB, B), (-HL, HL, DEPTH, B)): abox(A, x0, x1, y0, y1, Q - 0.55, Q + 0.05, C['bjelke'] if front == 'pel' else C['bet'], ())
    if front == 'pel':
        P = lambda z: C['dyp'] if z < -0.7 else C['tang_'] if z < 0.3 else C['pelr'] if z < 0.9 else C['pel']
        front_pel(W, -E + 0.2, E - 0.2, Q - 0.08, BOT, P, C['mork'], C['steinv'], C['bjelke'], C['dekk_'], rr, dekk=[-25.0, -22.6, -17.2, -14.4, -11.6, -8.8, -6.0, -3.2, -0.4, 2.4, 5.4, 10.6, 13.6, 16.6, 19.6, 22.6, 25.4], skip=STIGER, mu=C['steinm'])
        for x in (-23.1, -15.0, -2.6, 5.4, 13.2, 21.1): tang(W, (x, -0.02), 0.17, rr, C['tang_'], C['dyp'], -0.6, 0.35, 5)
        tones = toner('plank', (0.47, 0.435, 0.385), 5, 0.15, 0.08, 'tre', 0.0); planker(A, -HL, HL, 0.36, 9.6, Q, tones, rr, 0.21, md=C['mork'])
        for k in range(9): x = -E + (2 * E) * k / 9; beam(A, (x + 0.02, 0.18, Q + 0.03), (x + 2 * E / 9 - 0.02, 0.18, Q + 0.03 + rr.uniform(-0.01, 0.01)), 0.34, 0.3, C['bjelke'])
        abox(A, -HL, HL, 9.52, 9.64, Q - 0.1, Q + 0.012, C['bjelke'], ('-z',)); golv(A, -HL, HL, 9.64, DEPTH, Q, C['grus'])
    else:
        if front == 'spunt':
            ru = m('spunt', (0.35, 0.235, 0.17), 0.12, 'jern', 0.5); rv = m('spuntv', (0.20, 0.165, 0.12), 0.25, 'jern', 0.4); front_spunt(W, -E, E, Q - 0.8, BOT, lambda z: C['dyp'] if z < -1.2 else C['tang_'] if z < -0.2 else rv if z < 0.6 else ru)
        for k in range(18):                                        # the capping beam, cast in lengths
            x = -E + 2 * E * k / 18; abox(A, x + 0.012, x + 2 * E / 18 - 0.012, -0.05, KERB, Q - 0.9, Q + 0.12, C['betl'], ('+y',))
            if k % 5 != 3: abox(A, x + 0.1, x + 2 * E / 18 - 0.1 - (0.7 if k % 3 == 1 else 0), 0.06, 0.34, Q + 0.12, Q + 0.124, C['gul'], ('-z',))
        golv(A, -HL, HL, KERB, DEPTH, Q, C['asf'] if dekke == 'asf' else C['betl'])
        if dekke == 'bet':
            for k in range(1, 9): x = -HL + 6 * k; abox(A, x - 0.012, x + 0.012, KERB, DEPTH, Q, Q + 0.002, C['svart'], ('-z',))
            for y in (5.0, 9.6): abox(A, -HL, HL, y - 0.012, y + 0.012, Q, Q + 0.002, C['svart'], ('-z',))
        for x in [-25.0 + 3.85 * k for k in range(14)]:             # rubber fenders, and big tyres between them on the small and the old quays
            if min(abs(x - q) for q in STIGER) < 0.7: continue
            if LOOK in 'ef' and round((x + 25) / 3.85) % 2: D.dekklett(W, (x, -0.17, Q - 1.0), C['dekk_'], 0.58, 0.15, 16); [tau(W, [(x + s * 0.12, -0.15, Q - 0.45), (x + s * 0.2, -0.04, Q + 0.13), (x + s * 0.2, 0.3, Q + 0.14)], 0.02, C['galvd'], 4) for s in (-1, 1)]
            else: acyl(W, (x, -0.14, -1.7), (x, -0.14, Q + 0.02), 0.14, lambda z: C['gummi'], 8); [atorus(W, (x, -0.14, z), (0, 0, 1), 0.145, 0.02, lambda a: C['galvd'], 8, 4) for z in (-0.9, 0.6, 1.9)]
        # the drop spot under the crane, painted and half gone; a line people keep inside
        x0, y0 = K.DROP[0] - 1.6, K.DROP[1] - 1.2
        for k in range(4): abox(A, x0, x0 + 3.2 - 0.5 * (k % 2), y0 + 0.8 * k, y0 + 0.8 * k + 0.1, Q, Q + 0.004, C['gul'], ('-z',))
        for k in range(13): abox(A, -HL + 0.6 + 4.1 * k, -HL + 0.6 + 4.1 * k + 3.0, KERB + 2.0, KERB + 2.1, Q, Q + 0.003, C['gul'], ('-z',))
        for k, (gx, gy) in enumerate(((-21.0, 6.0), (6.2, 5.0), (21.5, 9.0))): abox(A, gx - 0.3, gx + 0.3, gy - 0.3, gy + 0.3, Q, Q + 0.006, C['svart'], ('-z',)); [abox(A, gx - 0.27 + 0.11 * q, gx - 0.23 + 0.11 * q, gy - 0.27, gy + 0.27, Q + 0.006, Q + 0.012, C['galvd'], ('-z',)) for q in range(5)]
    for x in STIGER: stige(A, x, Q, -2.2, C['galvd'])
    for k in range(8):
        puller(A, -24.5 + 7 * k)
        if k in ((0, 2, 4, 5, 7) if front == 'pel' else (1, 4, 6)): fortoyd(A, -24.5 + 7 * k, rr, 1 if k % 2 else -1)
    S.ut(A, dekkvaer); S.ut(W, sidevaer)

HL2 = 38.4                                                         # half the length of the longer quay (core/01-world.js UNIT_L)
def vinge(front, dekke, fine):
    """the longer quay's two ends (steg 325): what stands outside the common quay at the places that take the vessels of 60 and 75 m. The same
    front, deck and fenders as the quay it carries on, a bollard and a tyre or two, a ladder at the outer end, and what is left lying at the end of a quay"""
    A = Acc('vinge'); W = Acc('vingevegg'); T = Acc('vingeting'); E = HL + 0.4; B = DEPTH + 0.4; rr = random.Random(17); pel = front == 'pel'
    side = (C['steinv'], C['steinv'], C['steinm']) if pel else (C['dyp'], C['tang_'], C['bet'])
    if fine and pel: tones = toner('plank', (0.47, 0.435, 0.385), 5, 0.15, 0.08, 'tre', 0.0)
    if fine and front == 'spunt': ru = m('spunt', (0.35, 0.235, 0.17), 0.12, 'jern', 0.5); rv = m('spuntv', (0.20, 0.165, 0.12), 0.25, 'jern', 0.4)
    for s in (-1, 1):
        a, b = sorted((s * E, s * HL2)); ut = s * HL2
        for p, q, n in (((ut, B), (ut, 0), (s, 0, 0)), ((b, B), (a, B), (0, 1, 0))) + ((((a, 0), (b, 0), (0, -1, 0)),) if front == 'bet' or not fine else ()):
            w = Vegg(p, q); nn = max(1, round(w.L / (0.8 if n[1] < 0 else 2.0))) if fine else 1; zt = Q - (0.1 if pel and not fine else 0.9 if n[1] < 0 else 0.55)
            for z0, z1, mt in ((BOT, -1.6, side[0]), (-1.6, 0.6, side[1]), (0.6, zt, side[2])):
                for k in range(nn): W.poly([w.P(w.L * k / nn, vasskant(z0, k, nn, zt)), w.P(w.L * (k + 1) / nn, vasskant(z0, k + 1, nn, zt)), w.P(w.L * (k + 1) / nn, vasskant(z1, k + 1, nn, zt)), w.P(w.L * k / nn, vasskant(z1, k, nn, zt))], mt, n)
        if not fine:
            abox(A, a, b, 0, KERB, Q - 0.6, Q + 0.12, C['bjelke'] if pel else C['betl']); golv(A, a, b, KERB, B, Q, C['trev'] if pel else C['asf'] if dekke == 'asf' else C['bet'], 9.0); continue
        u, v = sorted((ut, ut - s * 0.4)); abox(A, u, v, KERB, B, Q - 0.55, Q + 0.05, C['bjelke'] if pel else C['bet'], ()); abox(A, *sorted((s * E, ut - s * 0.4)), DEPTH, B, Q - 0.55, Q + 0.05, C['bjelke'] if pel else C['bet'], ())
        i, o = sorted((s * E, ut - s * 0.4))
        if pel:
            P = lambda z: C['dyp'] if z < -0.7 else C['tang_'] if z < 0.3 else C['pelr'] if z < 0.9 else C['pel']
            front_pel(W, a + 0.2, b - 0.2, Q - 0.08, BOT, P, C['mork'], C['steinv'], C['bjelke'], C['dekk_'], rr, dekk=[s * x for x in (28.6, 31.4, 34.2, 37.0)], mu=C['steinm'])
            planker(A, i, o, 0.36, DEPTH, Q, tones, rr, 0.21, md=C['mork'])
            for k in range(2): beam(A, (a + 5.5 * k + 0.02, 0.18, Q + 0.03), (a + 5.5 * (k + 1) - 0.02, 0.18, Q + 0.03 + rr.uniform(-0.01, 0.01)), 0.34, 0.3, C['bjelke'])
        else:
            if front == 'spunt': front_spunt(W, a, b, Q - 0.8, BOT, lambda z: C['dyp'] if z < -1.2 else C['tang_'] if z < -0.2 else rv if z < 0.6 else ru)
            for k in range(4):
                x = a + (b - a) * k / 4; abox(A, x + 0.012, x + (b - a) / 4 - 0.012, -0.05, KERB, Q - 0.9, Q + 0.12, C['betl'], ('+y',))
                if k != 2: abox(A, x + 0.1, x + (b - a) / 4 - 0.1, 0.06, 0.34, Q + 0.12, Q + 0.124, C['gul'], ('-z',))
            golv(A, i, o, KERB, DEPTH, Q, C['asf'] if dekke == 'asf' else C['betl'])
            if dekke == 'bet':
                for y in (5.0, 9.6): abox(A, i, o, y - 0.012, y + 0.012, Q, Q + 0.002, C['svart'], ('-z',))
            for x in (28.9, 32.75, 36.6):
                acyl(W, (s * x, -0.14, -1.7), (s * x, -0.14, Q + 0.02), 0.14, lambda z: C['gummi'], 8); [atorus(W, (s * x, -0.14, z), (0, 0, 1), 0.145, 0.02, lambda a: C['galvd'], 8, 4) for z in (-0.9, 0.6, 1.9)]
        stige(A, s * 35.2, Q, -2.2, C['galvd'])
        for x in (s * 31.5, s * 37.2): puller(A, x)
        # the end of a quay is where things are put away: a stack of tubs, a heap of net or pots, pallets on edge, an old boat's fender
        n = kartabel; mt = C['karo'] if LOOK in 'bf' else C['karb']
        if s < 0: [n(T, -33.0 - 1.35 * (k % 2), 17.2 + 1.2 * (k // 2), 0.04 * (k % 3 - 1), (4, 3)[k], mt, rr) for k in range(2)]; garnhaug(T, (-35.2, 7.6, Q), 1.5, 1.0, 0.75, rr, C['garn'], C['tau_'], C['flott'], 8, 2, 0.06, True)
        else: [palle(T, 33.6 + 1.5 * k, 19.4, (7, 3)[k], rr, 0.05 * (k - 1)) for k in range(2)]; container(T, (30.4, 11.5, Q), 'y', 'contr' if LOOK in 'bdf' else 'contb')
    if fine: S.ut(A, dekkvaer); S.ut(W, sidevaer); S.ut(T)
    else: S.ut(A); S.ut(W)

# the old quays' poles stand behind the houses and at the deck's end, never along the face where the lines and the nets go, and the light over
# the quay is an enamel lamp on a bent arm on the walls: the poles, the wires between them, the arms (x, the wall's y, z over the deck)
GAMLE = dict(P=((-27.0, 23.9), (1.6, 23.9), (12.95, 23.6), (26.9, 12.5)), par=((0, 1), (1, 2), (2, 3)))
VEGGLAMPE = {'d': ((-18.9, 9.95, 3.9), (-7.0, 9.95, 3.9)), 'b': ((-25.4, 9.95, 4.1), (-9.1, 9.95, 4.1), (-0.4, 10.15, 4.1))}
lampepos = lambda P, vegg=(): [(x, y - 0.75, Q + 8.85) for x, y in P] + [(x, y - 0.72, Q + z - 0.12) for x, y, z in vegg]
def vegglampe(A, x, y, z):
    """an enamel lamp under its bent arm on a wall facing the sea"""
    tau(A, [(x, y, Q + z), (x, y - 0.2, Q + z + 0.32), (x, y - 0.5, Q + z + 0.42), (x, y - 0.72, Q + z + 0.22)], 0.017, C['svart'], 6); abox(A, x - 0.06, x + 0.06, y - 0.03, y, Q + z - 0.08, Q + z + 0.08, C['svart'], ('+y',))
    acyl(A, (x, y - 0.72, Q + z + 0.20), (x, y - 0.72, Q + z + 0.02), 0.05, lambda z: C['groennp'], 12, r1=0.24); acyl(A, (x, y - 0.72, Q + z + 0.06), (x, y - 0.72, Q + z - 0.02), 0.09, lambda z: C['lampe'], 8, r1=0.055)

def stolper(tre, P=((-24.0, 1.4), (0.0, 1.4), (24.0, 1.4), (-6.0, 23.0), (12.0, 23.0)), par=((0, 1), (1, 2), (3, 4), (1, 3)), ring=3.0, vegg=()):
    """the lamps: creosoted poles with an enamel lamp and the wires between them on the old quays, steel masts with a flood light on the new"""
    A = Acc('stolper'); tops = []
    for k, (x, y) in enumerate(P):
        if tre:
            acyl(A, (x, y, Q - 0.05), (x, y, Q + 9.2), 0.13, lambda z: C['pel'], 8, r1=0.095); beam(A, (x, y, Q + 8.75), (x, y - 0.75, Q + 9.0), 0.035, 0.035, C['galvd'])
            acyl(A, (x, y - 0.75, Q + 9.02), (x, y - 0.75, Q + 8.86), 0.05, lambda z: C['groennp'], 10, r1=0.26); acyl(A, (x, y - 0.75, Q + 8.9), (x, y - 0.75, Q + 8.82), 0.1, lambda z: C['lampe'], 8, r1=0.06); beam(A, (x - 0.35, y, Q + 8.45), (x + 0.35, y, Q + 8.45), 0.07, 0.09, C['pel'])
            for s in (-0.28, 0.28): acyl(A, (x + s, y, Q + 8.5), (x + s, y, Q + 8.62), 0.035, lambda z: C['hvit'], 6)
            tops.append(V((x, y, Q + 8.6)))
        else:
            acyl(A, (x, y, Q), (x, y, Q + 0.3), 0.17, lambda z: C['galvd'], 8); acyl(A, (x, y, Q + 0.3), (x, y, Q + 9.0), 0.085, lambda z: C['galv'], 8, r1=0.05); beam(A, (x, y + 0.05, Q + 8.98), (x, y - 0.75, Q + 9.04), 0.05, 0.05, C['galv']); obox(A, (x, y - 0.55, Q + 8.94), (0.2, 0, 0), (0, 0.3, 0.02), (0, 0, 0.05), C['svart']); obox(A, (x, y - 0.55, Q + 8.885), (0.16, 0, 0), (0, 0.25, 0.017), (0, 0, 0.006), C['lampe'])
            abox(A, x - 0.05, x + 0.05, y - 0.1, y - 0.08, Q + 0.7, Q + 1.1, C['galvd'])
    if tre:
        for i, j in par:
            for s in (-0.28, 0.28): tau(A, heng(tops[i] + V((s, 0, 0)), tops[j] + V((s, 0, 0)), 0.55, 7), 0.012, C['svart'], 3)
    for q in vegg: vegglampe(A, *q)
    # a life ring on its post with its line, the fire hose's box
    acyl(A, (ring, 1.2, Q), (ring, 1.2, Q + 1.65), 0.045, lambda z: C['rodt'], 7); abox(A, ring - 0.38, ring + 0.38, 1.16, 1.2, Q + 0.82, Q + 1.62, C['hvit']); atorus(A, (ring, 1.12, Q + 1.2), (0, 1, 0), 0.30, 0.065, lambda a: C['orange'] if ((a + 0.4) / (math.pi / 2)) % 1 > 0.3 else C['hvit'], 24, 7)
    S.ut(A)


# ---------- ice, bunkers ----------
def dreieskive(A):
    acyl(A, (SX, SY, CZ - 0.3), (SX, SY, CZ + 0.2), 0.62, lambda z: C['galvd'], 14); acyl(A, (SX, SY, CZ + 0.2), (SX, SY, CZ + 0.9), 0.3, lambda z: C['galv'], 10)

def ishus():
    """an old ice house: boards on timber legs, a corrugated roof, a stair up to its hatch"""
    A = Acc('ishus'); W = Acc('ishusv'); R = Acc('ishust'); rr = random.Random(5); z0, z1 = Q + 6.4, Q + 8.7; r = 1.5; dreieskive(A)
    for sx in (-1, 1):
        for sy in (-1, 1): beam(A, (SX + sx * 1.62, SY + sy * 1.62, Q), (SX + sx * 1.5, SY + sy * 1.5, z0), 0.24, 0.24, C['bjelke'], (0, 1, 0)); abox(A, SX + sx * 1.62 - 0.25, SX + sx * 1.62 + 0.25, SY + sy * 1.62 - 0.25, SY + sy * 1.62 + 0.25, Q, Q + 0.25, C['bet'])
        beam(A, (SX + sx * 1.6, SY - 1.6, Q + 0.6), (SX + sx * 1.52, SY + 1.5, Q + 4.4), 0.06, 0.18, C['bjelke'], (1, 0, 0)); beam(A, (SX + sx * 1.6, SY + 1.6, Q + 0.6), (SX + sx * 1.52, SY - 1.5, Q + 4.4), 0.06, 0.18, C['bjelke'], (1, 0, 0))
        for z in (Q + 4.6, z0 - 0.12): beam(A, (SX + sx * 1.55, SY - 1.8, z), (SX + sx * 1.55, SY + 1.8, z), 0.14, 0.22, C['bjelke'])
    beam(A, (SX - 1.6, SY + 1.62, Q + 0.6), (SX + 1.5, SY + 1.55, Q + 4.4), 0.06, 0.18, C['bjelke'], (0, 1, 0)); tones = toner('isbord', (0.80, 0.79, 0.74) if LOOK == 'b' else (0.52, 0.15, 0.11), 4, 0.06, 0.12, 'malt', 0.08)
    ri = 1.1
    for a, b, gavl in (((-r, -r), (r, -r), True), ((r, -r), (r, r), False), ((r, r), (-r, r), True), ((-r, r), (-r, -r), False)):
        w = Vegg((SX + a[0], SY + a[1]), (SX + b[0], SY + b[1])); top = (lambda s: z1 + (r - abs(s - r)) * ri / r) if gavl else (lambda s: z1); op = [(r - 0.55, r + 0.55, z0 + 0.7, z0 + 2.2)] if gavl and a[1] > 0 else []
        staaende(W, w, z0 - 0.15, top, op, tones, rr, 0.24, 0.1, (0.5, 1.6), (r,) if gavl else ())
        if op: dor(A, S.Gl, w, r, z0 + 0.7, 1.1, 1.5, C['hvitk'], C['hvitk'], C['svart'])
    abox(W, SX - r, SX + r, SY - r, SY + r, z0 - 0.2, z0 - 0.14, C['bjelke']); saltak(R, SX - r, SX + r, SY - r, SY + r, z1, ri, 'y', 'bolge', m('istak', (0.44, 0.42, 0.40), 0.25, 'blikk', 0.28), rr, C['hvitk'], C['mork'], 0.25, 0.22, h=0.16, rows=2)
    stige(A, SX + 0.2, z0 + 0.7, Q, C['galvd'], SY + r + 0.22); tekst('IS', 0.95, m('bokst', (0.88, 0.88, 0.84) if LOOK != 'b' else (0.12, 0.22, 0.36), 0.3), (SX, SY - r - 0.03, z0 + 1.6)); S.ut(A); S.ut(W, veggvaer(z0, z1, 0.82)); S.ut(R, takvaer(z1, z1 + ri)); S.boks(SX - 1.9, SX + 1.9, SY - 1.9, SY + 2.1, Q, z1 + ri)

def iscontainer():
    """the small new plant's ice machine: a white container on a steel frame, with the cooling unit on its roof"""
    A = Acc('iscont'); W = Acc('iscontv'); z0, z1 = Q + 6.4, Q + 9.0; x0, x1, y0, y1 = SX - 1.22, SX + 1.22, SY - 2.4, SY + 3.66; dreieskive(A); rr = random.Random(6)
    for x in (x0 + 0.1, x1 - 0.1):
        for y in (y0 + 0.1, y1 - 0.1): beam(A, (x, y, Q), (x, y, z0), 0.16, 0.16, C['galv'], (0, 1, 0)); abox(A, x - 0.2, x + 0.2, y - 0.2, y + 0.2, Q, Q + 0.03, C['galvd'])
        beam(A, (x, y0, z0 - 0.1), (x, y1, z0 - 0.1), 0.14, 0.2, C['galv']); tau(A, [(x, y0 + 0.1, Q + 0.4), (x, y1 - 0.1, z0 - 0.4)], 0.03, C['galv'], 4); tau(A, [(x, y1 - 0.1, Q + 0.4), (x, y0 + 0.1, z0 - 0.4)], 0.03, C['galv'], 4)
    for y in (y0 + 0.1, y1 - 0.1): beam(A, (x0, y, z0 - 0.1), (x1, y, z0 - 0.1), 0.14, 0.2, C['galv'])
    container(W, (x0, y0, z0), 'y', 'conth', L=y1 - y0); abox(A, x0 + 0.3, x1 - 0.3, y1 - 2.2, y1 - 0.6, z1, z1 + 0.9, C['galv'])
    for y in (y1 - 1.8, y1 - 1.0): acyl(A, (SX, y, z1 + 0.9), (SX, y, z1 + 0.94), 0.34, lambda z: C['svart'], 14)
    stige(A, x1 - 0.5, z0, Q, C['galv'], y1 + 0.16); tekst('IS', 1.0, C['band'], (SX, y0 - 0.05, z0 + 1.3)); S.ut(A); S.ut(W, veggvaer(z0, z1 + 2, 0.92, 1.02)); S.boks(x0 - 0.3, x1 + 0.3, y0 - 0.2, y1 + 0.6, Q, z1 + 1.0)

def silo(x=SX, y=SY, r=2.0, z0=Q + 7.6, z1=Q + 13.0, skive=True, txt='IS'):
    """a steel silo in rings on its frame, the ladder in its cage, the railing on top, rust from the seams"""
    A = Acc('silo%d' % int(x)); B = Acc('silos%d' % int(x)); g = m('siloplate', (0.76, 0.78, 0.79), 0.45, 'jern', 0.05); P = lambda rr_, z: [(x + math.cos(a) * rr_, y + math.sin(a) * rr_, z) for a in [2 * math.pi * k / 24 for k in range(24)]]
    n = max(2, round((z1 - z0) / 1.35)); R = [P(0.34, z0 - 1.5), P(r, z0)]
    for k in range(n): a, b = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n; R += [P(r, a + 0.02), P(r, b - 0.03), P(r + 0.03, b - 0.03), P(r + 0.03, b)]
    R += [P(r * 0.55, z1 + 0.4), P(0.3, z1 + 0.55)]; band = 2 + 4 * (n - 2)
    rings(B, R, lambda i, k: C['band'] if skive and i in (band, band + 1) else g, True, True)
    if skive: dreieskive(A)
    q = r * 0.74
    for sx in (-1, 1):
        for sy in (-1, 1): acyl(A, (x + sx * q, y + sy * q, Q), (x + sx * q, y + sy * q, z0 - 0.1), 0.11, lambda z: C['galv'], 8); abox(A, x + sx * q - 0.25, x + sx * q + 0.25, y + sy * q - 0.25, y + sy * q + 0.25, Q, Q + 0.2, C['bet'])
        tau(A, [(x + sx * q, y - q, Q + 0.4), (x + sx * q, y + q, z0 - 2.4)], 0.04, C['galv'], 5); tau(A, [(x + sx * q, y + q, Q + 0.4), (x + sx * q, y - q, z0 - 2.4)], 0.04, C['galv'], 5)
    tau(A, [(x - q, y + q, Q + 0.4), (x + q, y + q, z0 - 2.4)], 0.04, C['galv'], 5)
    for z in (z0 - 2.2, z0 - 0.15): atorus(A, (x, y, z), (0, 0, 1), q * 1.42, 0.07, lambda a: C['galv'], 4 if z < z0 - 1 else 20, 5, math.pi / 4, math.pi / 4 + 2 * math.pi)
    lx = x + r + 0.2
    for s in (-0.22, 0.22): tau(A, [(lx, y + s, Q), (lx, y + s, z1 + 1.4)], 0.022, C['galv'], 4)
    z = Q + 0.4
    while z < z1 + 1.0: tau(A, [(lx, y - 0.22, z), (lx, y + 0.22, z)], 0.014, C['galv'], 3); z += 0.32
    z = Q + 2.6
    while z < z1 + 1.2: atorus(A, (lx + 0.02, y, z), (0, 0, 1), 0.38, 0.015, lambda a: C['galv'], 8, 3, -math.pi / 2, math.pi / 2); z += 1.1
    for a in (-0.9, 0.0, 0.9): tau(A, [(lx + 0.02 + 0.38 * math.cos(a), y + 0.38 * math.sin(a), Q + 2.6), (lx + 0.02 + 0.38 * math.cos(a), y + 0.38 * math.sin(a), z1 + 1.2)], 0.012, C['galv'], 3)
    for h in (0.75, 1.3): atorus(A, (x, y, z1 + h), (0, 0, 1), r - 0.08, 0.02, lambda a: C['galv'], 20, 4)
    for k in range(8): a = 2 * math.pi * (k + 0.5) / 8; tau(A, [(x + math.cos(a) * (r - 0.08), y + math.sin(a) * (r - 0.08), z1), (x + math.cos(a) * (r - 0.08), y + math.sin(a) * (r - 0.08), z1 + 1.3)], 0.018, C['galv'], 4)
    if txt: tekst(txt, 1.05, C['hvit'], (x, y - r - 0.05, z0 + (z1 - z0) * (n - 1.5) / n))
    S.ut(A); S.ut(B, veggvaer(z0, z1 + 2, 0.9, 1.03, 1.0, 3, 0.25)); S.boks(x - r - 0.3, x + r + 0.6, y - r - 0.3, y + r + 0.3, Q, z1 + 1.4)

def bunkers():
    """the diesel: the tank in its bund, the pipe on its feet to the pump at the face, the hose on its reel"""
    A = Acc('bunkers'); T = Acc('tank'); tx, ty = K.TANK; px, py = K.PUMP; tm = K.C['tank']; zt = Q + 2.2
    abox(A, tx - 5.5, tx + 5.5, ty - 2.6, ty + 2.6, Q, Q + 0.1, C['bet'], ('-z',))
    for a in ((tx - 5.5, tx + 5.5, ty + 2.4, ty + 2.6), (tx - 5.5, tx + 5.5, ty - 2.6, ty - 2.4), (tx - 5.5, tx - 5.3, ty - 2.4, ty + 2.4), (tx + 5.3, tx + 5.5, ty - 2.4, ty + 2.4)): abox(A, *a, Q, Q + 0.95, C['bet'], ('-z',))
    for s in (-3.0, 3.0): abox(A, tx + s - 0.2, tx + s + 0.2, ty - 1.15, ty + 1.15, Q + 0.1, Q + 1.25, C['bet'], ('-z',))
    R = lambda x, r: [(x, ty + math.cos(a) * r, zt + math.sin(a) * r) for a in [2 * math.pi * k / 22 for k in range(22)]]
    prof = [(-4.95, 0.35), (-4.85, 0.85), (-4.62, 1.2), (-4.4, 1.33)] + [(-4.4 + 8.8 * k / 6 + d, r) for k in range(1, 6) for d, r in ((-0.03, 1.33), (-0.03, 1.36), (0.03, 1.36), (0.03, 1.33))] + [(4.4, 1.33), (4.62, 1.2), (4.85, 0.85), (4.95, 0.35)]
    rings(T, [R(tx + a, b) for a, b in prof], lambda i, k: tm)
    acyl(A, (tx, ty, zt + 1.3), (tx, ty, zt + 1.55), 0.32, lambda z: C['galvd'], 12); tau(A, [(tx + 2.6, ty, zt + 1.3), (tx + 2.6, ty, zt + 2.2), (tx + 2.8, ty, zt + 2.3), (tx + 2.9, ty, zt + 2.1)], 0.035, C['galv'], 5)
    for s in (-0.2, 0.2): tau(A, [(tx - 1.6 + s, ty - 1.62, Q + 0.1), (tx - 1.6 + s, ty - 1.42, zt + 0.7), (tx - 1.6 + s, ty - 0.5, zt + 1.38)], 0.02, C['galv'], 4)
    for k in range(7): z = Q + 0.4 + 0.3 * k; tau(A, [(tx - 1.8, ty - 1.62 + 0.2 * (z - Q) / 2.9, z), (tx - 1.4, ty - 1.62 + 0.2 * (z - Q) / 2.9, z)], 0.013, C['galv'], 3)
    tekst('DIESEL', 0.7, m('tankt', (0.62, 0.12, 0.09), 0.3), (tx + 2.3, ty - 1.385, zt + 0.05))
    tau(A, [(tx - 4.0, ty - 0.6, zt - 1.1), (tx - 4.0, ty - 1.4, Q + 0.6), (tx - 4.0, ty - 3.2, Q + 0.42), (px + 0.6, ty - 3.2, Q + 0.36)], 0.05, C['galvd'], 7); tau(A, [(px + 0.6, ty - 3.2, Q + 0.36), (px + 0.6, py + 0.7, Q + 0.36), (px + 0.35, py + 0.3, Q + 0.55)], 0.05, C['galvd'], 7)
    for y in range(int(py + 3), int(ty - 3), 3): abox(A, px + 0.45, px + 0.75, y - 0.06, y + 0.06, Q, Q + 0.31, C['bet'], ('-z',))
    atorus(A, (px + 0.6, 9.0, Q + 0.55), (0, 0, 1), 0.13, 0.018, lambda a: C['rodt'], 12, 4); acyl(A, (px + 0.6, 9.0, Q + 0.36), (px + 0.6, 9.0, Q + 0.56), 0.03, lambda z: C['galvd'], 6)
    # the pump's cupboard, its counter behind a pane, the lamp over it, the reel with the hose
    r_ = C['rodt'] if LOOK in 'db' else m('pumpe', (0.88, 0.88, 0.86), 0.35); abox(A, px - 0.6, px + 0.6, py - 0.4, py + 0.4, Q, Q + 0.1, C['bet'], ('-z',)); abox(A, px - 0.5, px + 0.5, py - 0.32, py + 0.32, Q + 0.1, Q + 1.72, r_, ('-z',)); abox(A, px - 0.54, px + 0.54, py - 0.36, py + 0.36, Q + 1.72, Q + 1.78, C['galvd'], ())
    abox(A, px - 0.36, px + 0.36, py - 0.335, py - 0.32, Q + 1.12, Q + 1.52, C['svart'], ('+y',)); abox(A, px - 0.3, px + 0.3, py - 0.34, py - 0.335, Q + 1.3, Q + 1.44, m('teller', (0.70, 0.74, 0.62), 0.6), ('+y',)); abox(A, px - 0.44, px + 0.44, py - 0.327, py - 0.32, Q + 0.2, Q + 1.0, C['galvd'], ('+y',))
    for q in (0.42, 1.02): atorus(A, (px + 0.6 + (q - 0.42) * 0.5, py, Q + 1.0), (1, 0, 0), 0.46, 0.02, lambda a: C['rustj'], 18, 4)
    acyl(A, (px + 0.55, py, Q + 1.0), (px + 0.95, py, Q + 1.0), 0.07, lambda z: C['galvd'], 7)
    for k in range(4): atorus(A, (px + 0.64 + 0.065 * k, py, Q + 1.0), (1, 0, 0), 0.32 + 0.03 * (k % 2), 0.035, lambda a: C['gummi'], 18, 5)
    beam(A, (px + 0.98, py, Q), (px + 0.98, py, Q + 1.0), 0.08, 0.05, C['galvd'], (0, 1, 0)); tau(A, [(px + 0.7, py - 0.32, Q + 0.9), (px + 0.5, py - 0.5, Q + 0.45), (px - 0.1, py - 0.56, Q + 0.28), (px - 0.6, py - 0.45, Q + 0.6), (px - 0.64, py - 0.24, Q + 1.25)], 0.028, C['gummi'], 5)
    beam(A, (px - 1.46, py + 0.14, Q), (px - 1.46, py + 0.14, Q + 2.6), 0.06, 0.06, C['galv'], (0, 1, 0)); abox(A, px - 2.1, px - 0.8, py + 0.06, py + 0.1, Q + 1.95, Q + 2.6, C['rodt']); tekst('BUNKERS', 0.24, C['hvit'], (px - 1.45, py + 0.045, Q + 2.28)); acyl(A, (px - 0.85, py + 0.25, Q + 0.05), (px - 0.85, py + 0.25, Q + 0.6), 0.085, lambda z: C['rodt'], 9)
    S.ut(A); S.ut(T, veggvaer(Q, zt + 1.4, 0.86, 1.03, 1.0, 9, 0.3)); S.boks(tx - 5.6, tx + 5.6, ty - 2.7, ty + 2.7, Q, zt + 1.5)


# ---------- things ----------
def container(A, p, akse, key, L=6.06, B=2.44, H=2.59, dor_=True):
    """a container from its corner p, its length along akse: ribbed sides (blikk), its frame, the doors at the far end's opposite"""
    x, y, z = p; mt = C[key]; f = m(key + 'r', tuple(q * 0.86 for q in mt['rgb'][:3]) if 'rgb' in mt else (0.4, 0.4, 0.4), 0.25, 'jern', 0.12); lx, ly = (L, B) if akse == 'x' else (B, L)
    w = [Vegg((x, y), (x + lx, y)), Vegg((x + lx, y), (x + lx, y + ly)), Vegg((x + lx, y + ly), (x, y + ly)), Vegg((x, y + ly), (x, y))]
    for q in w:
        n = max(1, round(q.L / 0.36)); e = q.L < 3
        for k in range(n):                                          # the wall is folded: out, slant, in, slant
            a, b = 0.12 + (q.L - 0.24) * k / n, 0.12 + (q.L - 0.24) * (k + 1) / n; c = b - a
            if e and dor_ and q is (w[1] if akse == 'x' else w[0]): q.pl(A, a, b, z + 0.12, z + H - 0.1, -0.02, mt); continue
            pr = ((a, -0.035), (a + 0.28 * c, -0.035), (a + 0.5 * c, 0.0), (a + 0.78 * c, 0.0), (b, -0.035))
            for (s0, o0), (s1, o1) in zip(pr, pr[1:]): A.poly([q.P(s0, z + 0.12, o0), q.P(s1, z + 0.12, o1), q.P(s1, z + H - 0.1, o1), q.P(s0, z + H - 0.1, o0)], mt, q.n)
        q.box(A, 0.0, q.L, z, z + 0.14, -0.06, 0.012, f, ('+y',)); q.box(A, 0.0, q.L, z + H - 0.11, z + H, -0.06, 0.012, f, ('+y',)); q.box(A, 0.0, 0.13, z, z + H, -0.06, 0.012, f, ('+y',)); q.box(A, q.L - 0.13, q.L, z, z + H, -0.06, 0.012, f, ('+y',))
        if e and dor_ and q is (w[1] if akse == 'x' else w[0]):
            q.box(A, q.L / 2 - 0.02, q.L / 2 + 0.02, z + 0.14, z + H - 0.1, -0.02, 0.006, f, ('+y',))
            for s in (0.45, 0.95, q.L - 0.95, q.L - 0.45): tau(A, [q.P(s, z + 0.1, 0.03), q.P(s, z + H - 0.08, 0.03)], 0.02, C['galv'], 5); q.box(A, s - 0.02, s + 0.18, z + 1.05, z + 1.09, 0.03, 0.05, C['galv'])
    A.poly([(x, y, z + H - 0.02), (x + lx, y, z + H - 0.02), (x + lx, y + ly, z + H - 0.02), (x, y + ly, z + H - 0.02)], mt, (0, 0, 1))

def kasselett(A, c, b, mt, topp):
    """one fish box in a stack; only the top one is open"""
    c = V(c); e1 = V((math.cos(b), math.sin(b), 0)); e2 = V((-e1.y, e1.x, 0)); R = lambda l, w, z: [c + e1 * (sx * l) + e2 * (sy * w) + V((0, 0, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    rings(A, [R(0.365, 0.17, 0), R(0.375, 0.18, 0.15), R(0.39, 0.19, 0.15), R(0.39, 0.19, 0.18)], lambda i, k: mt, False, False)
    if topp:
        q = [R(0.39, 0.19, 0.18), R(0.365, 0.165, 0.18), R(0.35, 0.15, 0.02)]
        for i in range(2):
            for k in range(4): j = (k + 1) % 4; o = (q[i][k] + q[i][j]) / 2 - c; A.poly([q[i][k], q[i][j], q[i + 1][j], q[i + 1][k]], mt, (0, 0, 1) if i == 0 else (-o.x, -o.y, 0.05))
        A.poly(q[2], mt, (0, 0, 1))
def karskall(A, c, a, mt):
    """a tub with another on it: its outside and its feet"""
    c = V(c); u = V((math.cos(a), math.sin(a), 0)); v = V((-u.y, u.x, 0)); R = lambda l, b, z, r=0.10: [c + u * (sx * (l / 2 - q)) + v * (sy * (b / 2 - w)) + V((0, 0, z)) for sx, sy, q, w in ((-1, -1, r, 0), (1, -1, r, 0), (1, -1, 0, r), (1, 1, 0, r), (1, 1, r, 0), (-1, 1, r, 0), (-1, 1, 0, r), (-1, -1, 0, r))]
    rings(A, [R(1.1, 0.9, 0.11), R(1.15, 0.95, 0.14), R(1.16, 0.96, 0.69), R(1.2, 1.0, 0.69), R(1.2, 1.0, 0.76)], lambda i, k: mt, True, True)
    for x in (-0.42, 0.0, 0.42): obox(A, c + u * x + V((0, 0, 0.055)), u * 0.07, v * 0.44, V((0, 0, 0.055)), mt, ('+z', '-z'))
def kartabel(A, x, y, a, n, mt, rr, lokk=False, fill=None):
    for k in range(n):
        c, b = (x + rr.uniform(-0.03, 0.03), y + rr.uniform(-0.03, 0.03), Q + 0.80 * k), a + rr.uniform(-0.05, 0.05)
        if k < n - 1: karskall(A, c, b, mt)
        else: kar(A, c, b, mt, lokk=lokk, fill=fill)
def kassestabel(A, x, y, a, n, ms, rr, p=True):
    """fish boxes on a pallet, three across, n high"""
    if p: pall(A, (x, y, Q), a, C['paller'])
    u = V((math.cos(a), math.sin(a), 0)); z = Q + (0.145 if p else 0.0)
    for i in range(3 if p else 1):
        h = n if i < 2 else max(1, n - rr.choice((0, 0, 1, 2)))
        for k in range(h): c = V((x, y, z + 0.185 * k)) + u * ((i - 1) * 0.4 if p else 0) + V((rr.uniform(-0.012, 0.012), rr.uniform(-0.012, 0.012), 0)); kasselett(A, c, a + math.pi / 2 + rr.uniform(-0.03, 0.03), ms[(k + i) % len(ms)] if rr.random() < 0.85 else rr.choice(ms), k == h - 1)
def palle(A, x, y, n, rr, a=0.05):
    """empty pallets in a pile"""
    for k in range(n): c = V((x + rr.uniform(-0.04, 0.04), y + rr.uniform(-0.04, 0.04), Q + 0.145 * k)); b = a + rr.uniform(-0.05, 0.05); (pall(A, c, b, C['paller']) if k == n - 1 else pallelett(A, c, b))
def teiner(A, x, y, n, a, rr, mn):
    """pots folded flat in a pile: the top one whole, of those under it the frame and the edge of the netting"""
    for k in range(n - 1):
        b = a + rr.uniform(-0.06, 0.06); u = V((math.cos(b), math.sin(b), 0)); v = V((-u.y, u.x, 0)); c = V((x, y, Q + 0.14 * k + 0.06)); H = [c + u * sx * 0.75 + v * sy * 0.5 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        tau(A, H + [H[0]], 0.022, C['rustj'], 4); [A.poly([H[i] - V((0, 0, 0.05)), H[(i + 1) % 4] - V((0, 0, 0.05)), H[(i + 1) % 4] + V((0, 0, 0.05)), H[i] + V((0, 0, 0.05))], mn, (H[i] + H[(i + 1) % 4]) / 2 - c) for i in range(4)]
    teine(A, (x, y, Q + 0.14 * (n - 1)), a, C['rustj'], mn, C['orange'], flat=True)
def pallelett(A, c, a):
    u = V((math.cos(a), math.sin(a), 0)); v = V((-u.y, u.x, 0)); [obox(A, c + v * y + V((0, 0, 0.05)), u * 0.6, v * 0.05, V((0, 0, 0.05)), C['paller'], ('-z', '+z')) for y in (-0.36, 0, 0.36)]; obox(A, c + V((0, 0, 0.122)), u * 0.6, v * 0.4, V((0, 0, 0.022)), C['paller'], ('+z',))
def fat(A, x, y, mt, z=None):
    """an oil drum"""
    z = Q if z is None else z; rings(A, [[(x + math.cos(a) * r, y + math.sin(a) * r, z + h) for a in [2 * math.pi * k / 14 for k in range(14)]] for r, h in ((0.285, 0.0), (0.285, 0.29), (0.30, 0.3), (0.285, 0.31), (0.285, 0.57), (0.30, 0.58), (0.285, 0.59), (0.285, 0.86), (0.295, 0.88), (0.27, 0.88), (0.27, 0.86))], lambda i, k: mt)
def tralle(A, x, y, a):
    """a pallet truck left where it was"""
    u = V((math.cos(a), math.sin(a), 0)); v = V((-u.y, u.x, 0)); P = lambda s, t, z: V((x, y, Q)) + u * s + v * t + V((0, 0, z))
    for t in (-0.19, 0.19): obox(A, P(0.0, t, 0.09), u * 0.57, v * 0.08, V((0, 0, 0.03)), C['orange'])
    obox(A, P(-0.66, 0, 0.3), u * 0.1, v * 0.2, V((0, 0, 0.22)), C['orange']); acyl(A, P(-0.72, -0.12, 0.1), P(-0.72, 0.12, 0.1), 0.1, lambda z: C['gummi'], 10); tau(A, [P(-0.74, 0, 0.4), P(-1.0, 0, 1.15)], 0.022, C['orange'], 5); atorus(A, P(-1.03, 0, 1.25), tuple(u * 0.9 + V((0, 0, 0.3))), 0.13, 0.02, lambda q: C['svart'], 10, 4)
def slange(A, x, y, rr, mt): kveil(A, (x, y, Q), 0.34, mt, 3, 0.022, rr, 2)
def varebil(A, x, y, col, retn=1):
    """a small van parked by the wall, its nose to +y (retn 1) or -y"""
    b = m('bil', col, 0.6); P = lambda s, t, z: V((x + s, y + retn * t, Q + z)); W_, L2 = 0.92, 2.35
    prof = [(-L2, 0.42), (-L2, 1.0), (-L2 + 0.1, 1.86), (0.7, 1.90), (1.35, 1.16), (2.15, 0.98), (L2, 0.80), (L2, 0.42)]
    rings(A, [[P(s * (1 - 0.10 * max(0, z - 1.0)), t, z) for t, z in prof] for s in (-W_, W_)], lambda i, k: b, True, True); g = C['svart']
    A.poly([P(-W_ * 0.80, 0.80, 1.80), P(W_ * 0.80, 0.80, 1.80), P(W_ * 0.88, 1.32, 1.22), P(-W_ * 0.88, 1.32, 1.22)], g, V((0, retn, 0.8))); A.poly([P(-W_ * 0.75, -L2 - 0.012, 1.15), P(W_ * 0.75, -L2 - 0.012, 1.15), P(W_ * 0.75, -L2 + 0.075, 1.75), P(-W_ * 0.75, -L2 + 0.075, 1.75)], g, V((0, -retn, 0.1)))
    for s in (-1, 1):
        A.poly([P(s * W_ * 0.975, 0.0, 1.22), P(s * W_ * 0.975, 1.18, 1.22), P(s * W_ * 0.93, 0.72, 1.76), P(s * W_ * 0.93, 0.0, 1.76)], g, V((s, 0, 0)))
        for t in (-1.5, 1.5): acyl(A, P(s * 0.70, t, 0.33), P(s * 0.94, t, 0.33), 0.33, lambda z: C['gummi'], 14); acyl(A, P(s * 0.90, t, 0.33), P(s * 0.955, t, 0.33), 0.19, lambda z: C['galv'], 10)
        abox(A, *sorted((x + s * 0.60, x + s * 0.86)), *sorted((y + retn * (L2 - 0.03), y + retn * (L2 + 0.012))), Q + 0.72, Q + 0.86, C['hvit']); abox(A, *sorted((x + s * 0.72, x + s * 0.88)), *sorted((y - retn * (L2 - 0.03), y - retn * (L2 + 0.012))), Q + 0.9, Q + 1.2, C['rodt'])
    abox(A, x - W_, x + W_, y - L2 - 0.03, y + L2 + 0.03, Q + 0.40, Q + 0.58, C['svart'])


# ---------- the plants' doors ----------
def portrom(A, w, s, trim, dyp=6.5, tak=None, bak=None):
    """the big door's opening in the wall w at s: the dark room the forklift drives into, the frame, the housing over the door"""
    a, b = s - DW / 2, s + DW / 2; z0, z1 = Q, Q + DH; i = C['inne']; P = w.P
    for q in (a, b): A.poly([P(q, z0, 0), P(q, z0, -dyp), P(q, z1, -dyp), P(q, z1, 0)], i, w.u * (1 if q == a else -1))
    A.poly([P(a, z1, 0), P(b, z1, 0), P(b, z1, -dyp), P(a, z1, -dyp)], i, (0, 0, -1)); A.poly([P(a, z0 + 0.004, 0), P(b, z0 + 0.004, 0), P(b, z0 + 0.004, -dyp), P(a, z0 + 0.004, -dyp)], C['betv'], (0, 0, 1)); A.poly([P(a, z0, -dyp), P(b, z0, -dyp), P(b, z1, -dyp), P(a, z1, -dyp)], i, w.n)
    for q in range(3): w.box(A, a + 0.5 + q * (DW - 1.0) / 2 - 0.45, a + 0.5 + q * (DW - 1.0) / 2 + 0.45, z0, z0 + 0.8 * (1 + (q * 2) % 3), -dyp + 0.05, -dyp + 1.05, C['karb'] if q != 1 else C['karg'])
    w.box(A, a + DW * 0.3, a + DW * 0.7, z1 - 0.1, z1 - 0.05, -3.2, -2.9, C['lampe'])
    for q in (a - 0.14, b): w.box(A, q, q + 0.14, z0, z1 + 0.14, -0.05, 0.10, trim)
    w.box(A, a - 0.14, b + 0.14, z1, z1 + 0.16, -0.05, 0.12, trim)
    for q in (a - 0.32, b + 0.32): acyl(A, P(q, Q, 0.42), P(q, Q + 0.95, 0.42), 0.075, lambda z: C['gul'], 9)     # the posts that keep the truck off the frame

def port(m_, ribbe=True):
    """the door that goes up: the sections of a modern door with a row of panes, in the door's own frame (DOOR in the game)"""
    A = Acc('DOOR_'); a, b = DX - DW / 2, DX + DW / 2; n = round(DH / 0.6); h = DH / n
    for k in range(n):
        z = Q + h * k; abox(A, a, b, DY - 0.05, DY - 0.01, z + 0.006, z + h - 0.006, m_, ()); 
        for q in (0.33, 0.66): abox(A, a, b, DY - 0.056, DY - 0.05, z + h * q - 0.012, z + h * q + 0.012, m_, ('+y',))
    abox(A, a + 0.02, b - 0.02, DY - 0.035, DY - 0.015, Q, Q + DH, C['svart']); z = Q + h * (n // 2 + 1)
    for k in range(4): c = a + DW * (k + 0.5) / 4; abox(A, c - DW * 0.095, c + DW * 0.095, DY - 0.066, DY - 0.05, z + 0.1, z + h - 0.1, C['svart'], ('+y',)); abox(A, c - DW * 0.08, c + DW * 0.08, DY - 0.07, DY - 0.066, z + 0.13, z + h - 0.13, C['ruteglass'], ('+y',))
    abox(A, a, b, DY - 0.06, DY - 0.005, Q, Q + 0.05, C['gummi']); o = A.done(); o.name = 'DOOR'; return o


# ---------- a building ----------
def hus(x0, x1, y0, y1, ze, rise, akse, kled, tones, tak=None, mv=None, op=None, vegger='fhbv', zb=0.0, renne=None, monne=None, oh=0.35, og=0.3, seed=1, cc=0.27, damp=0.72, lys=1.05, sokkel=None, h=0.2, topp=None, rows=None, moss=0.35, sett=None, hjorne=None, omr=None):
    """a building's walls with their openings, and its gabled roof (rise 0: no roof here). Heights over the deck. kled: staa, ligg, staal, elem, mur;
    op: {side: [(kind, s, z, b, h, ...)]} with the sides f (to the sea), h (east), b, v; kind v a window (panes), d a door (leaf, pane), p the
    plant's own door, r a grille, l a closed loading door, k an opening left dark. s runs from the left as one looks at the wall"""
    rr = random.Random(seed); W = Acc('vegg%d' % seed); A = Acc('del%d' % seed); R = Acc('tak%d' % seed); z0, e = Q + zb, Q + ze; op = op or {}; mv = mv or C['hvitk']; omr_ = C['hvitk'] if omr is None else omr
    V_ = {'f': Vegg((x0, y0), (x1, y0)), 'h': Vegg((x1, y0), (x1, y1)), 'b': Vegg((x1, y1), (x0, y1)), 'v': Vegg((x0, y1), (x0, y0))}
    for k in vegger:
        w = V_[k]; gavl = rise and akse == ('y' if k in 'fb' else 'x'); q = w.L / 2; top = topp[k] if topp and k in topp else (lambda s, q=q: e + rise * (1 - abs(s - q) / q) - 0.02) if gavl else (lambda s: e); brk = (q,) if gavl else (); O = op.get(k, []); ho = [(s - b / 2, s + b / 2, Q + z, Q + z + h_) for _, s, z, b, h_, *_ in O if _ != 'r']; ho = [(a, b, c, d) for a, b, c, d in ho]
        if kled == 'staa': staaende(W, w, z0, top, ho, tones, rr, cc, cc * 0.44, (0.35, 1.3) if k == 'f' else (0.9,) if k != 'b' else (), brk=brk)
        elif kled == 'ligg': flat(W, w, z0, top, ho, tones[0], 0.0, 3.0, 3.0, brk); liggende(W, w, z0, top, ho, tones, rr, cc, brk)
        elif kled == 'staal': staal(W, w, z0, top, ho, tones[0], cc, brk=brk)
        elif kled == 'elem': element(W, w, z0, top, ho, tones[0], tones[1], cc, brk=brk)
        else: flat(W, w, z0, top, ho, tones[0], 0.0, 1.5, 1.2, brk)
        if sokkel:
            hh, sm = sokkel; cuts = sorted((s - b / 2, s + b / 2) for kd, s, z, b, *_ in O if z < hh and kd != 'r'); a = -0.05
            for p, u in cuts + [(w.L + 0.05, None)]:
                if p - a > 0.05: w.box(W, a, p, Q, Q + hh, -0.05, 0.05, sm, ('+y', '-z'))
                a = u if u is not None else a
        for o in O:
            kd, s, z, b, h_ = o[:5]; r = o[5:]
            if kd == 'v': D.vindu(A, S.Gl, w, s, Q + z, b, h_, omr_, C['ramme'], C['ruteglass'], r[0] if r else (2, 2), omr=0.1 if kled in ('staa', 'ligg') else 0.0 if kled == 'mur' else 0.06, brett=kled != 'staal', inn=0.05 if kled != 'mur' else 0.14, bak=C['mork'] if rr.random() < 0.72 else None); 
            if kd == 'v':                                          # curtains in some of them, half drawn
                t = rr.random()
                if t < 0.34: w.pl(A, s - b / 2 + 0.05, s - b / 2 + b * 0.24, Q + z + 0.05, Q + z + h_ - 0.05, -(0.075 if kled != 'mur' else 0.165), C['gardin']); w.pl(A, s + b / 2 - b * 0.24, s + b / 2 - 0.05, Q + z + 0.05, Q + z + h_ - 0.05, -(0.075 if kled != 'mur' else 0.165), C['gardin'])
                elif t < 0.5: w.pl(A, s - b / 2 + 0.05, s + b / 2 - 0.05, Q + z + h_ * 0.5, Q + z + h_ - 0.05, -(0.075 if kled != 'mur' else 0.165), C['gardin'])
            elif kd == 'd': D.dor(A, S.Gl, w, s, Q + z, b, h_, r[0], omr_, C['svart'], C['ruteglass'], r[2] if len(r) > 2 else kled in ('staa', 'ligg'), r[1] if len(r) > 1 else None, C['bet'] if z > 0.05 else None)
            elif kd == 'p': portrom(A, w, s, omr_ if omr is None and kled in ('staa', 'ligg') else K.C['trim'])
            elif kd == 'r': rist(A, w, s, Q + z, b, h_, C['galv'], C['mork'])
            elif kd == 'l':                                        # a loading door that stays shut
                n = max(3, round(h_ / 0.55)); a_, b_ = s - b / 2, s + b / 2; karm(A, w, a_, b_, Q + z, Q + z + h_, 0.0, -0.10, omr_)
                for i in range(n): w.pl(A, a_, b_, Q + z + h_ * i / n + 0.008, Q + z + h_ * (i + 1) / n - 0.008, -0.08, r[0])
                w.pl(A, a_, b_, Q + z, Q + z + h_, -0.095, C['svart']); w.box(A, a_ - 0.12, b_ + 0.12, Q + z + h_, Q + z + h_ + 0.14, 0.0, 0.08, omr_, ('+y',)); [w.box(A, c, c + 0.12, Q + z, Q + z + h_, 0.0, 0.08, omr_, ('+y',)) for c in (a_ - 0.12, b_)]
            elif kd == 'k': karm(A, w, s - b / 2, s + b / 2, Q + z, Q + z + h_, 0.0, -0.3, C['inne']); w.pl(A, s - b / 2, s + b / 2, Q + z, Q + z + h_, -0.3, C['mork'])
        hm = hjorne or (mv if kled in ('staa', 'ligg') else None)
        if hm:
            for s in (0.0, w.L): t = top(min(max(s, 1e-3), w.L - 1e-3)); w.box(A, s - (0.02 if s == 0 else 0.11), s + (0.11 if s == 0 else 0.02), z0, t, 0.0, 0.05, hm, ('+y',))
    zr = e + rise
    if tak and rise: zr = saltak(R, x0, x1, y0, y1, e, rise, akse, tak[0], tak[1], rr, mv, C['mork'], oh, og, renne, monne, h, rows)
    S.ut(W, veggvaer(z0, zr + 0.4, damp, lys, 0.84, seed)); S.ut(A); S.ut(R, takvaer(e, zr, seed, moss)); S.boks(x0 - 0.1, x1 + 0.1, y0 - 0.1, y1 + 0.1, Q, zr)
    return V_, zr

def heisbom(A, x, y, z, l=1.35):
    """the beam over a loft door with its block and rope"""
    beam(A, (x, y + 0.2, z), (x, y - l, z), 0.16, 0.2, C['bjelke']); beam(A, (x, y - 0.03, z - 0.75), (x, y - l * 0.62, z - 0.1), 0.09, 0.09, C['bjelke']); atorus(A, (x, y - l + 0.14, z - 0.2), (1, 0, 0), 0.075, 0.03, lambda a: C['svart'], 10, 5)
    acyl(A, (x - 0.045, y - l + 0.14, z - 0.32), (x + 0.045, y - l + 0.14, z - 0.32), 0.11, lambda q: C['rustj'], 10); tau(A, [(x, y - l + 0.05, z - 0.32), (x + 0.02, y - l + 0.12, z - 1.6), (x + 0.32, y - 0.1, z - 3.3), (x + 0.34, y - 0.08, z - 3.8)], 0.016, C['tau_'], 4)

def loftsdor(A, w, s, z, b, h, mt, mb):
    """a pair of boarded loft doors with their strap hinges, shut"""
    for i in range(2):
        a = s - b / 2 + i * b / 2; n = max(3, round(b / 2 / 0.13))
        for k in range(n): w.box(A, a + b / 2 * k / n + 0.004, a + b / 2 * (k + 1) / n - 0.004, Q + z, Q + z + h, 0.0, 0.055 + 0.005 * (k % 2), mt, ('+y',))
        for q in (0.16, 0.8): w.box(A, a + (0.0 if i == 0 else b / 2 - 0.55), a + (0.55 if i == 0 else b / 2), Q + z + h * q, Q + z + h * q + 0.055, 0.055, 0.07, C['svart'], ('+y',))
    for c in (s - b / 2 - 0.11, s + b / 2): w.box(A, c, c + 0.11, Q + z - 0.02, Q + z + h + 0.1, 0.0, 0.07, mb, ('+y',))
    w.box(A, s - b / 2, s + b / 2, Q + z + h, Q + z + h + 0.1, 0.0, 0.07, mb, ('+y',)); w.box(A, s - b / 2 - 0.15, s + b / 2 + 0.15, Q + z - 0.12, Q + z - 0.02, 0.0, 0.2, C['bjelke'], ('+y',))


# ---------- the six ----------
KASSER = lambda: [C['kasseb'], C['kasseb'], C['kasseg']]
def bygg_d():
    A = Acc('d_del'); rr = random.Random(21); hv = toner('hvitbord', (0.86, 0.855, 0.81), 5, 0.035, 0.16, 'malt', 0.09); ro = toner('rodbord', (0.49, 0.135, 0.095), 5, 0.07, 0.12, 'malt', 0.08); gr = toner('graabord', (0.50, 0.475, 0.435), 5, 0.12, 0.08, 'tre', 0.0)
    et = m('eternitt', (0.43, 0.43, 0.41), 0.1, 'eternitt', 0.10); bl = m('blikktak', (0.40, 0.29, 0.245), 0.2, 'blikk', 0.30); gd = m('gronndor', (0.13, 0.27, 0.20), 0.22, 'malt', 0.12); rd = m('roddor', (0.42, 0.11, 0.09), 0.2, 'malt', 0.14)
    Vm, zr = hus(-19.5, -6.5, DY, 22.5, 4.95, 4.35, 'y', 'staa', hv, ('plan', et), C['hvitk'], {'f': [('p', 6.5, 0, DW, DH), ('v', 2.3, 1.25, 1.0, 1.25, (2, 3)), ('v', 10.7, 1.25, 1.0, 1.25, (2, 3)), ('v', 2.9, 4.75, 0.95, 1.2, (2, 3)), ('v', 10.1, 4.75, 0.95, 1.2, (2, 3)), ('v', 6.5, 7.35, 0.6, 0.7, (2, 2))],
        'v': [('v', 3.0, 1.25, 1.0, 1.25, (2, 3)), ('v', 9.0, 3.4, 0.9, 1.0, (2, 2))], 'h': [('v', 8.0, 3.5, 0.9, 1.0, (2, 2))], 'b': [('v', 3.0, 1.25, 1.0, 1.25, (2, 3)), ('d', 6.5, 0.15, 1.0, 2.05, gd), ('v', 10.0, 4.75, 0.95, 1.2, (2, 3)), ('v', 3.0, 4.75, 0.95, 1.2, (2, 3))]}, renne=C['galvd'], monne=m('moneblikk', (0.36, 0.37, 0.36), 0.25, 'jern', 0.2), seed=3, sokkel=(0.3, C['sokkelgraa']), damp=0.62, rows=5, moss=0.5)
    f = Vm['f']; loftsdor(A, f, 6.5, 4.6, 1.5, 1.95, gd, C['hvitk']); heisbom(A, DX, DY, Q + 8.45); f.box(A, 3.55, 9.45, Q + 3.80, Q + 4.34, 0.0, 0.07, C['hvit'], ('+y',)); tekst('FISKEMOTTAK', 0.52, C['svart'], (DX, DY - 0.075, Q + 4.06)); lampe(A, f, 4.2, Q + 3.1, C['svart'], C['lampe']); lampe(A, f, 8.8, Q + 3.1, C['svart'], C['lampe'])
    nedlop(A, f, 0.12, Q + 4.8, Q, C['galvd'], 0.1, 0.1); nedlop(A, f, 12.88, Q + 4.8, Q, C['galvd'], 0.1, 0.1); skap(A, f, 11.9, Q + 1.1, 0.5, 0.75, 0.22, C['galv'], C['svart']); ror(A, f, 11.9, Q + 1.85, Q + 4.6, 0.05, 0.025, C['galvd']); pipe(A, -10.6, 19.4, Q + 6.4, Q + 10.3, 0.72, m('tegl', (0.41, 0.20, 0.15), 0.1, 'betong', 0.12), C['svart'])
    # the low red shed against it, its roof falling away from the house
    k = lambda s: Q + 4.15 - 1.25 * s / 7.0; Vs, _ = hus(-6.5, 0.4, 11.6, 21.0, 2.9, 0, 'y', 'staa', ro, None, C['hvitk'], {'f': [('d', 1.0, 0.0, 1.0, 2.05, rd, (0.5, 0.5, 1.25)), ('v', 3.3, 1.15, 1.3, 1.0, (3, 2)), ('v', 5.4, 1.15, 1.3, 1.0, (3, 2))], 'h': [('v', 2.4, 1.2, 1.0, 0.95, (2, 2)), ('l', 6.6, 0.0, 2.2, 2.3, gd)]}, vegger='fhb', seed=5, sokkel=(0.18, C['sokkelgraa']), topp={'f': k, 'b': lambda s: Q + 2.9 + 1.25 * s / 7.0}, damp=0.6)
    R = Acc('d_pult'); e = 0.35; takflate(R, (0.4 + e, 11.2, Q + 2.87), (0.4 + e, 21.4, Q + 2.87), (-6.5, 11.2, Q + 4.2), (-6.5, 21.4, Q + 4.2), 'plan', bl, rr, C['mork'], rows=2); beam(R, (0.4 + e, 11.18, Q + 2.86), (-6.5, 11.18, Q + 4.19), 0.03, 0.2, C['hvitk']); beam(R, (0.4 + e, 11.2, Q + 2.84), (0.4 + e, 21.4, Q + 2.84), 0.03, 0.17, C['hvitk']); renna(R, (0.86, 11.3, Q + 2.84), (0.86, 21.3, Q + 2.80), C['galvd']); S.ut(R, takvaer(Q + 2.9, Q + 4.2, 8, 0.2))
    # the little red gabled one to the west
    Vl, _ = hus(-26.2, -20.3, 12.4, 20.0, 2.75, 2.2, 'y', 'staa', ro, ('plan', bl), C['hvitk'], {'f': [('l', 4.2, 0.0, 1.9, 2.2, m('hvitdor', (0.80, 0.79, 0.74), 0.2, 'malt', 0.2))], 'v': [('v', 2.5, 1.1, 1.0, 0.9, (3, 2)), ('v', 5.5, 1.1, 1.0, 0.9, (3, 2))]}, seed=6, sokkel=(0.18, C['sokkelgraa']), damp=0.58, rows=3, moss=0.2)
    # an unpainted store to the east, where the gear is kept
    Vg, _ = hus(6.2, 12.0, 13.4, 21.2, 2.7, 2.1, 'y', 'staa', gr, ('plan', bl), m('graalist', (0.44, 0.42, 0.385), 0.08, 'tre'), {'f': [('l', 2.9, 0.0, 2.3, 2.3, m('tjaerdor', (0.17, 0.14, 0.12), 0.15, 'tre')), ('v', 5.0, 1.2, 0.6, 0.7, (2, 2))], 'h': [('v', 3.0, 1.1, 0.8, 0.8, (2, 2))]}, seed=7, damp=0.55, rows=3, moss=0.3, omr=C['graalist'] if 'graalist' in C else None)
    # what stands about
    T = S.T; kassestabel(T, -25.2, 8.4, 0.05, 6, KASSER(), rr); kassestabel(T, -23.7, 8.5, -0.04, 4, KASSER(), rr); kassestabel(T, -18.2, 8.9, 0.02, 5, KASSER(), rr)
    for q, x in enumerate((-5.7, -5.1, -4.5)): tonne(T, (x, 10.9 - 0.1 * (q % 2), Q), C['tonne_'], C['tonnej'], seg=10)
    tonne(T, (-1.2, 10.7, Q + 0.23), C['tonne_'], C['tonnej'], seg=10, lying=(1, 0.15, 0)); kar(T, (-2.6, 10.3, Q), 0.1, C['karo'], lokk=True); kar(T, (-17.4, 9.0, Q), 0.05, C['karg'])
    garnhaug(T, (-22.0, 11.0, Q), 1.5, 0.9, 0.75, rr, C['garn'], C['tau_'], C['flott'], 11, 4, 0.055, True); garnhaug(T, (14.6, 12.6, Q), 1.4, 1.1, 0.8, rr, C['garnb'], C['tau_'], C['flott'], 11, 4, 0.055, True)
    for q, (x, y, z) in enumerate(((5.6, 12.72, 0.27), (5.34, 13.16, 0.27), (5.60, 13.02, 0.68), (12.5, 13.0, 0.27))): blaase(T, (x, y, Q + z), 0.27, C['blaaseo'] if q != 1 else C['hvit'], C['blaaset'], (0.3, 0.2 * q, 1))
    teiner(T, 24.6, 11.0, 5, 0.05, rr, C['garn'])
    teine(T, (22.6, 11.2, Q), 0.2, C['rustj'], C['garn'], C['orange']); kassestabel(T, 10.6, 11.6, 0.3, 3, [C['kasser'], C['kasseg']], rr); fat(T, 13.0, 17.0, C['fat']); fat(T, 13.0, 17.7, C['rustj']); slange(T, -21.8, 7.0, rr, C['gummi']); slange(T, 5.0, 3.4, rr, C['taub']); slange(T, 20.8, 3.0, rr, C['tau_']); tralle(T, -3.2, 9.6, 2.4); pall(T, (9.0, 12.2, Q), 0.1, C['paller']); pall(T, (9.02, 12.21, Q + 0.145), 0.16, C['paller'])
    S.ut(A); ishus(); return dict(sign=[-25.9, -23.1, Q + 1.0, Q + 2.4, -12.31])

def bygg_b():
    A = Acc('b_del'); rr = random.Random(22); ro = toner('rodbord', (0.50, 0.135, 0.095), 5, 0.07, 0.13, 'malt', 0.07); hv = toner('hvitbord', (0.86, 0.855, 0.81), 5, 0.035, 0.16, 'malt', 0.07); ok = toner('okerbord', (0.74, 0.52, 0.21), 5, 0.05, 0.13, 'malt', 0.06); gr = toner('graabord', (0.50, 0.475, 0.435), 5, 0.12, 0.08, 'tre', 0.0)
    sk = m('skifertak', (0.33, 0.335, 0.34), 0.25, 'skifer', 0.05); et = m('eternitt', (0.44, 0.44, 0.42), 0.1, 'eternitt', 0.08); tg = m('teltak', (0.47, 0.24, 0.165), 0.15, 'takstein', 0.10); bl = m('blikktak', (0.40, 0.29, 0.245), 0.2, 'blikk', 0.30)
    gd = m('gronndor', (0.13, 0.27, 0.20), 0.22, 'malt', 0.10); hd = m('hvitdor', (0.80, 0.79, 0.74), 0.2, 'malt', 0.16); bd = m('blaador', (0.16, 0.27, 0.36), 0.22, 'malt', 0.10); mo = m('moneblikk', (0.36, 0.37, 0.36), 0.25, 'jern', 0.2); SP = (0.35, C['sokkelgraa'])
    V1, z1 = hus(-26.1, -17.7, DY, 23.5, 5.7, 4.5, 'y', 'staa', ro, ('plan', sk), C['hvitk'], {'f': [('v', 1.4, 1.2, 1.0, 1.35, (2, 3)), ('v', 7.0, 1.2, 1.0, 1.35, (2, 3)), ('v', 1.7, 5.75, 0.85, 1.1, (2, 3)), ('v', 6.7, 5.75, 0.85, 1.1, (2, 3)), ('l', 4.2, 0.0, 2.3, 2.75, gd)],
        'v': [('v', 2.0, 1.2, 1.0, 1.3, (2, 3)), ('v', 5.0, 1.2, 1.0, 1.3, (2, 3)), ('v', 8.0, 1.2, 1.0, 1.3, (2, 3)), ('v', 3.5, 4.0, 0.9, 1.1, (2, 3)), ('v', 6.5, 4.0, 0.9, 1.1, (2, 3)), ('v', 9.5, 4.0, 0.9, 1.1, (2, 3))], 'b': [('v', 2.0, 1.2, 1.0, 1.3, (2, 3)), ('d', 5.0, 0.2, 1.0, 2.05, gd)]}, vegger='fbv', renne=C['galvd'], monne=mo, seed=31, sokkel=SP, rows=5, moss=0.35, oh=0.22)
    V2, z2 = hus(-17.4, -8.6, DY, 23.5, 6.1, 4.7, 'y', 'staa', hv, ('plan', et), C['hvitk'], {'f': [('p', 4.4, 0, DW, DH), ('v', 1.35, 1.25, 0.95, 1.3, (2, 3)), ('v', 7.45, 1.25, 0.95, 1.3, (2, 3)), ('v', 1.9, 5.0, 0.95, 1.2, (2, 3)), ('v', 6.9, 5.0, 0.95, 1.2, (2, 3))], 'b': [('l', 4.4, 0.0, 2.6, 2.8, hd)]}, vegger='fb', renne=C['galvd'], monne=mo, seed=32, sokkel=SP, rows=5, moss=0.45, oh=0.22, damp=0.66)
    V3, z3 = hus(-8.3, 0.4, DY + 0.3, 23.0, 5.2, 4.4, 'y', 'staa', ok, ('plan', tg), C['hvitk'], {'f': [('d', 1.5, 0.05, 1.0, 2.05, hd, (0.5, 0.5, 1.25)), ('v', 4.0, 1.2, 1.0, 1.3, (2, 3)), ('v', 6.9, 1.2, 1.0, 1.3, (2, 3)), ('v', 1.7, 4.1, 0.9, 1.15, (2, 3)), ('v', 7.0, 4.1, 0.9, 1.15, (2, 3)), ('v', 4.35, 7.3, 0.6, 0.75, (2, 2))],
        'h': [('v', 2.0, 1.2, 1.0, 1.3, (2, 3)), ('v', 4.6, 1.2, 1.0, 1.3, (2, 3)), ('d', 7.2, 0.2, 1.0, 2.05, hd), ('v', 10.0, 1.2, 1.0, 1.3, (2, 3)), ('v', 3.2, 3.7, 0.9, 1.05, (2, 3)), ('v', 6.2, 3.7, 0.9, 1.05, (2, 3)), ('v', 9.2, 3.7, 0.9, 1.05, (2, 3))]}, vegger='fhb', renne=C['galvd'], monne=mo, seed=33, sokkel=SP, rows=5, moss=0.4, oh=0.22)
    # a pair of loft doors on each, the hoist beam at the top
    loftsdor(A, V1['f'], 4.2, 5.75, 1.45, 1.9, hd, C['hvitk']); heisbom(A, -21.9, DY, z1 - 0.75); loftsdor(A, V2['f'], 4.4, 4.95, 1.5, 1.95, gd, C['hvitk']); loftsdor(A, V2['f'], 4.4, 7.75, 1.25, 1.55, gd, C['hvitk']); heisbom(A, DX, DY, z2 - 0.6); loftsdor(A, V3['f'], 4.35, 4.0, 1.45, 1.9, bd, C['hvitk']); heisbom(A, -3.95, DY + 0.3, z3 - 0.7, 1.25)
    f = V2['f']; f.box(A, 1.45, 7.35, Q + 4.02, Q + 4.56, 0.0, 0.07, C['hvit'], ('+y',)); tekst('FISKEMOTTAK', 0.52, m('bokstblaa', (0.10, 0.20, 0.36), 0.3), (DX, DY - 0.075, Q + 4.28))
    for w, s in ((V2['f'], 2.35), (V2['f'], 6.45), (V1['f'], 2.75), (V3['f'], 2.4)): lampe(A, w, s, Q + 3.0, C['svart'], C['lampe'])
    for w, s, z in ((V1['f'], 0.1, 5.5), (V1['f'], 8.3, 5.5), (V2['f'], 8.72, 5.9), (V3['f'], 8.6, 5.0)): nedlop(A, w, s, Q + z, Q, C['galvd'], 0.1, 0.1)
    skap(A, V2['f'], 0.55, Q + 1.0, 0.45, 0.7, 0.2, C['galv'], C['svart']); skap(A, V3['h'], 0.8, Q + 1.0, 0.5, 0.7, 0.2, C['galv'], C['svart']); tb = m('tegl', (0.41, 0.20, 0.15), 0.1, 'betong', 0.12); pipe(A, -20.4, 18.5, z1 - 2.2, z1 + 0.6, 0.72, tb, C['svart']); pipe(A, -3.0, 17.0, z3 - 1.6, z3 + 0.7, 0.72, tb, C['svart'])
    # the net store to the east, open to the sea under its roof
    Vn, _ = hus(5.8, 12.6, 14.0, 22.0, 3.0, 2.3, 'y', 'staa', gr, ('plan', bl), C['hvitk'], {'f': [('k', 3.4, 0.0, 3.4, 2.6)], 'h': [('v', 2.6, 1.2, 0.9, 0.9, (3, 2)), ('v', 5.4, 1.2, 0.9, 0.9, (3, 2))]}, seed=34, damp=0.55, rows=3, moss=0.3)
    T = S.T; kassestabel(T, -25.2, 8.4, 0.05, 7, KASSER(), rr); kassestabel(T, -23.7, 8.4, -0.04, 5, KASSER(), rr); kassestabel(T, -18.2, 8.9, 0.02, 6, [C['kasser'], C['kasser'], C['kasseg']], rr); kartabel(T, -5.0, 9.3, 0.05, 2, C['karb'], rr); kartabel(T, -1.4, 9.4, -0.1, 2, C['karb'], rr, True); kartabel(T, -0.1, 9.5, 0.06, 1, C['karg'], rr)
    for q, (x, y) in enumerate(((-7.7, 9.6), (-7.1, 9.8), (6.4, 13.4), (7.0, 13.5), (6.7, 13.0))): tonne(T, (x, y, Q), C['tonne_'], C['tonnej'], seg=10)
    garnhaug(T, (9.2, 13.0, Q), 1.7, 0.9, 0.9, rr, C['garn'], C['tau_'], C['flott'], 12, 4, 0.055, True); garnhaug(T, (15.2, 11.8, Q), 1.3, 1.1, 0.7, rr, C['garnb'], C['tau_'], C['flott'], 11, 4, 0.055, True)
    teiner(T, 24.8, 12.0, 6, 0.04, rr, C['garn'])
    teiner(T, 22.9, 12.2, 3, 0.3, rr, C['garnb'])
    for q, (x, y, z) in enumerate(((12.1, 13.1, 0.28), (12.4, 12.62, 0.28), (12.66, 13.1, 0.28), (12.39, 12.95, 0.72))): blaase(T, (x, y, Q + z), 0.28, C['blaaseo'] if q % 3 else C['blaasep'], C['blaaset'], (0.3, 0.2 * q, 1))
    slange(T, -22.4, 6.9, rr, C['gummi']); slange(T, 5.2, 3.2, rr, C['taub']); slange(T, 20.6, 3.0, rr, C['tau_']); tralle(T, -3.1, 8.7, 2.7); fat(T, 13.4, 15.5, C['fat']); fat(T, 13.4, 16.2, C['fat']); varebil(T, 4.2, 18.0, (0.75, 0.76, 0.74), -1)
    S.ut(A); ishus(); return dict(sign=[-23.8, -20.0, Q + 3.35, Q + 5.25, -(DY - 0.09)])

def takting(A, x, y, z, b, l, h, vifter=1):
    """a cooling unit on a roof: its box on a frame, the fans on top, the fins at its sides"""
    for sx in (-1, 1):
        for sy in (-1, 1): beam(A, (x + sx * (b / 2 - 0.1), y + sy * (l / 2 - 0.1), z), (x + sx * (b / 2 - 0.1), y + sy * (l / 2 - 0.1), z + 0.35), 0.1, 0.1, C['galvd'], (0, 1, 0))
    abox(A, x - b / 2, x + b / 2, y - l / 2, y + l / 2, z + 0.35, z + 0.35 + h, C['galv'], ()); n = max(3, round(h / 0.16))
    for k in range(n): q = z + 0.42 + (h - 0.14) * k / n; abox(A, x - b / 2 - 0.02, x + b / 2 + 0.02, y - l / 2 - 0.02, y - l / 2, q, q + 0.05, C['galvd'], ('+y',)); 
    for k in range(vifter): xx = x - b / 2 + b * (k + 0.5) / vifter; r = min(b / vifter, l) * 0.42; atorus(A, (xx, y, z + 0.40 + h), (0, 0, 1), r, 0.05, lambda a: C['galvd'], 16, 5); A.poly([(xx + math.cos(a) * r, y + math.sin(a) * r, z + 0.37 + h) for a in [2 * math.pi * i / 14 for i in range(14)]], C['mork'], (0, 0, 1)); [obox(A, (xx, y, z + 0.39 + h), (math.cos(i * 1.047) * r, math.sin(i * 1.047) * r, 0), (-math.sin(i * 1.047) * 0.07, math.cos(i * 1.047) * 0.07, 0.02), (0, 0, 0.004), C['svart'], ('-z',)) for i in range(3)]

def flattak(x0, x1, y0, y1, z, mk, mp, h=0.45, t=0.22, seed=1):
    """a flat roof with its parapet and the flashing on top"""
    A = Acc('flatt%d' % seed); golv(A, x0 + t, x1 - t, y0 + t, y1 - t, z, mk, 3.0)
    for a in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1), (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t)): abox(A, *a, z - 0.02, z + h, mp, ('-z',)); abox(A, a[0] - 0.04, a[1] + 0.04, a[2] - 0.04, a[3] + 0.04, z + h, z + h + 0.05, C['galvd'], ())
    S.ut(A, lambda p, mt, n: (lambda f: (f, f, f * 0.98))(0.8 + 0.3 * bolger(p, 1.7)) if n.z > 0.8 and mt == mk else None)

def baldakin(A, w, s0, s1, z, d, mt, mu, stag=True, t=0.16):
    """a canopy over the doors: a frame in mt, corrugated under, hung in rods"""
    w.box(A, s0, s1, z, z + t, 0.0, d, mt, ('+y',)); w.box(A, s0 + 0.06, s1 - 0.06, z - 0.02, z, 0.05, d - 0.06, mu, ('+z',))
    if not stag:                                                   # (carried from below)
        n = max(2, round((s1 - s0) / 2.8)); [beam(A, w.P(s, z - 0.75, 0.03), w.P(s, z - 0.02, d * 0.8), 0.06, 0.09, mt) for s in [s0 + 0.2 + (s1 - s0 - 0.4) * k / (n - 1) for k in range(n)] if abs(w.P(s, 0, 0).x - DX) > DW / 2 + 0.3 or abs(w.n.x) > 0.5]
    if stag:
        n = max(2, round((s1 - s0) / 3.2))
        for k in range(n): s = s0 + 0.4 + (s1 - s0 - 0.8) * k / (n - 1); tau(A, [w.P(s, z + t, d - 0.15), w.P(s, z + t + 1.35, 0.02)], 0.022, C['galv'], 5)

def trapp(A, x, y, z1, n=14, b=1.0, dy=0.27):
    """a steel stair up along the east wall to a landing, with its rails"""
    for k in range(n): abox(A, x, x + b, y + dy * k, y + dy * k + 0.27, Q + (z1 - Q) * (k + 1) / n - 0.04, Q + (z1 - Q) * (k + 1) / n, C['galvd'], ())
    e = y + dy * n; abox(A, x, x + b, e, e + 1.5, z1 - 0.06, z1, C['galvd'], ())
    for q in (x + 0.02, x + b - 0.02): beam(A, (q, y, Q + 0.05), (q, e, z1 - 0.1), 0.05, 0.2, C['galv'])
    q = x + b - 0.02
    for h in (0.55, 1.05): tau(A, [(q, y, Q + h + 0.15), (q, e, z1 + h), (q, e + 1.5, z1 + h), (x, e + 1.5, z1 + h)], 0.02, C['galv'], 5)
    for k in range(6): t = k / 5; tau(A, [(q, y + (e - y) * t, Q + (z1 - Q) * t + 0.1), (q, y + (e - y) * t, Q + 1.05 + (z1 - Q) * t + 0.1 * (1 - t))], 0.018, C['galv'], 4)
    for a, c in ((q, e + 1.48), (q, e + 0.75)): tau(A, [(a, c, z1), (a, c, z1 + 1.05)], 0.018, C['galv'], 4)
    for yy in (e + 0.1, e + 1.4): beam(A, (x + b - 0.05, yy, Q), (x + b - 0.05, yy, z1), 0.08, 0.08, C['galv'], (0, 1, 0))

def bygg_e():
    A = Acc('e_del'); rr = random.Random(23); st = m('staalgraa', (0.235, 0.265, 0.285), 0.35, 'jern', 0.015); tk = m('staaltak', (0.30, 0.32, 0.33), 0.3, 'plate', 0.02); T = S.T; hv = m('staalhvit', (0.86, 0.87, 0.87), 0.35, 'jern', 0.01); pd = m('dorgraa', (0.72, 0.74, 0.75), 0.35)
    Vm, zr = hus(-19.5, -4.6, DY, 22.5, 5.6, 1.6, 'y', 'staal', [st], ('fals', tk), hv, {'f': [('p', 6.5, 0, DW, DH), ('v', 2.1, 1.2, 2.2, 1.1, (3, 1)), ('v', 12.2, 1.2, 2.4, 1.1, (3, 1)), ('d', 9.9, 0.05, 1.0, 2.1, pd, (0.6, 0.7, 1.1), False)], 'h': [('v', 3.0, 1.2, 1.8, 1.1, (2, 1)), ('v', 6.5, 1.2, 1.8, 1.1, (2, 1)), ('r', 9.6, 3.2, 1.2, 0.8)], 'b': [('l', 7.0, 0.0, 3.4, 3.6, pd)], 'v': [('v', 4.0, 3.4, 2.0, 0.9, (3, 1))]}, renne=C['galv'], seed=41, sokkel=(0.45, C['betl']), damp=0.8, lys=1.03, h=0.26, omr=hv, hjorne=hv, moss=0.0, cc=0.33)
    f = Vm['f']; baldakin(A, f, 3.9, 9.1, Q + DH + 0.75, 1.9, hv, C['galv']); f.box(A, 3.3, 9.7, Q + 5.42, Q + 6.08, 0.0, 0.09, m('skiltblaa', (0.08, 0.20, 0.34), 0.4), ('+y',)); tekst('FISKEMOTTAK', 0.62, C['hvit'], (DX, DY - 0.1, Q + 5.75))
    for s in (3.9, 9.1): f.box(A, s - 0.2, s + 0.2, Q + 4.3, Q + 4.55, 0.0, 0.24, C['svart'], ('+y',)); f.box(A, s - 0.17, s + 0.17, Q + 4.28, Q + 4.3, 0.03, 0.22, C['lampe'])
    skap(A, f, 0.65, Q + 0.6, 0.55, 1.0, 0.25, C['galv'], C['svart']); ror(A, f, 0.65, Q + 1.6, Q + 5.4, 0.06, 0.03, C['galv']); nedlop(A, f, 0.1, Q + 5.45, Q, C['galv'], 0.12, 0.1); nedlop(A, f, 14.8, Q + 5.45, Q, C['galv'], 0.12, 0.1); takting(A, -9.0, 18.0, zr - 1.0, 2.0, 1.5, 0.8)
    # the containers: the reefer below, the office with its windows on top, a stair up; the gear's container in the east
    B = Acc('e_cont'); container(B, (-26.6, 11.2, Q), 'x', 'conth'); container(B, (-26.6, 13.9, Q), 'x', 'contb'); container(B, (-26.6, 11.2, Q + 2.62), 'x', 'conth', dor_=False); w = Vegg((-26.6, 11.2), (-20.54, 11.2)); wv = Vegg((-26.6, 11.10), (-20.54, 11.10))   # (the windows stand out over the ribs of its wall)
    for s, b in ((1.6, 1.5), (3.6, 1.5)): wv.box(A, s - b / 2 - 0.05, s + b / 2 + 0.05, Q + 3.55, Q + 4.65, -0.10, -0.03, hv, ()); D.vindu(A, S.Gl, wv, s, Q + 3.6, b, 1.0, hv, C['ramme'], C['ruteglass'], (2, 1), inn=0.0, omr=0.07, o=0.04, bak=C['mork'])
    wv.box(A, 4.77, 5.83, Q + 2.68, Q + 4.82, -0.10, -0.03, hv, ()); D.dor(A, S.Gl, wv, 5.3, Q + 2.72, 0.95, 2.05, pd, hv, C['svart'], C['ruteglass'], False, (0.6, 0.6, 1.2)); w.box(A, 3.9, 6.6, Q + 2.52, Q + 2.6, 0.0, 1.2, C['galvd']); abox(B, -26.62, -26.6 + 0.02, 11.5, 13.3, Q + 0.4, Q + 2.3, C['svart'])
    for h in (0.55, 1.05): tau(A, [w.P(3.9, Q + 2.6 + h, 1.17), w.P(6.57, Q + 2.6 + h, 1.17), w.P(6.57, Q + 2.6 + h, 0.05)], 0.02, C['galv'], 5)
    for s in (3.92, 5.2, 6.57): tau(A, [w.P(s, Q + 2.55, 1.17), w.P(s, Q + 3.65, 1.17)], 0.02, C['galv'], 4)
    for k in range(11): w.box(A, 3.9 - 0.27 * (11 - k), 3.9 - 0.27 * (10 - k) + 0.02, Q + 2.6 * (k + 1) / 12 - 0.04, Q + 2.6 * (k + 1) / 12, 0.3, 1.15, C['galvd'])
    for o in (0.3, 1.13): tau(A, [w.P(0.95, Q + 0.05, o), w.P(3.9, Q + 2.5, o)], 0.05, C['galv'], 4)
    tau(A, [w.P(0.95, Q + 1.1, 1.15), w.P(3.9, Q + 3.65, 1.15)], 0.02, C['galv'], 5); container(B, (6.4, 18.8, Q), 'x', 'contr'); S.boks(-26.7, -20.4, 10.0, 16.4, Q, Q + 5.3); S.boks(6.3, 12.6, 18.7, 21.3, Q, Q + 2.7)
    # a drum for the nets, tubs, pallets, a boat trailer's worth of ropes
    kartabel(T, -18.6, 8.8, 0.0, 3, C['karb'], rr); kartabel(T, -17.3, 8.8, 0.04, 3, C['karb'], rr); kartabel(T, -3.4, 10.7, 0.05, 2, C['karo'], rr); kartabel(T, -2.1, 10.8, -0.03, 2, C['karo'], rr, True); kartabel(T, -0.7, 10.9, 0.08, 1, C['karb'], rr)
    kassestabel(T, -25.4, 8.3, 0.05, 6, KASSER(), rr); kassestabel(T, -23.9, 8.4, -0.04, 5, KASSER(), rr); garnhaug(T, (14.8, 12.0, Q), 1.5, 1.2, 0.8, rr, C['garn'], C['taub'], C['orange'], 13, 5, 0.05); notrull(T, 9.2, 13.6)
    palle(T, 24.6, 11.0, 6, rr)
    for q, (x, y, z) in enumerate(((13.0, 16.6, 0.3), (13.7, 16.7, 0.3), (13.3, 17.3, 0.3), (13.4, 16.8, 0.75))): blaase(T, (x, y, Q + z), 0.3, C['blaaseo'] if q % 3 else C['blaasep'], C['blaaset'], (0.3, 0.2 * q, 1))
    slange(T, -22.2, 6.8, rr, C['taub']); slange(T, 5.2, 3.4, rr, C['tau_']); fat(T, 13.1, 19.4, C['fat']); fat(T, 13.1, 20.1, C['fat']); varebil(T, 3.4, 19.6, (0.86, 0.87, 0.87), -1); soppel(T, -2.2, 14.0, C['groennp'])
    S.ut(A); S.ut(B, veggvaer(Q, Q + 6, 0.84, 1.03)); iscontainer(); return dict(sign=[-9.3, -5.5, Q + 3.1, Q + 5.0, -(DY - 0.06)])

def notrull(A, x, y):
    """a steel drum with a seine on it, on its stand"""
    for s in (-1, 1): atorus(A, (x + s * 1.25, y, Q + 1.0), (1, 0, 0), 0.95, 0.045, lambda a: C['groennp'], 20, 5); [beam(A, (x + s * 1.25, y, Q + 1.0), (x + s * 1.25, y + math.cos(k * math.pi / 3) * 0.95, Q + 1.0 + math.sin(k * math.pi / 3) * 0.95), 0.05, 0.05, C['groennp'], (1, 0, 0)) for k in range(6)]; [beam(A, (x + s * 1.42, y + t * 0.75, Q), (x + s * 1.42, y, Q + 1.05), 0.09, 0.09, C['galvd'], (1, 0, 0)) for t in (-1, 1)]
    rr = random.Random(9); R = [[(x + q, y + math.cos(a) * r * (1 + 0.05 * math.sin(3 * a + 4 * q)), Q + 1.0 + math.sin(a) * r * (1 + 0.05 * math.sin(2 * a + 7 * q))) for a in [2 * math.pi * k / 16 for k in range(16)]] for q, r in ((-1.2, 0.55), (-0.9, 0.76), (-0.4, 0.8), (0.1, 0.77), (0.6, 0.82), (1.0, 0.74), (1.2, 0.5))]; rings(A, R, lambda i, k: C['garnb'])
    for q in range(7): atorus(A, (x - 0.95 + 0.32 * q, y, Q + 1.0), (1, 0.06 * (q % 3 - 1), 0), 0.80, 0.022, lambda a: C['tau_'] if q % 2 else C['taub'], 16, 4)
def soppel(A, x, y, mt):
    """a waste skip with sloping ends"""
    prof = [(-1.5, 0.12), (-1.95, 1.3), (1.95, 1.3), (1.5, 0.12)]; rings(A, [[(x + a, y + s * 0.88, Q + z) for a, z in prof] for s in (-1, 1)], lambda i, k: mt, True, True)
    for s in (-1, 1): abox(A, x - 2.0, x + 2.0, y + s * 0.88 - 0.05, y + s * 0.88 + 0.05, Q + 1.24, Q + 1.34, mt); [abox(A, x + q - 0.04, x + q + 0.04, y + s * 0.9 - 0.04, y + s * 0.9 + 0.04, Q + 0.14, Q + 1.24, mt) for q in (-1.2, -0.4, 0.4, 1.2)]
    A.poly([(x - 1.9, y - 0.82, Q + 1.305), (x + 1.9, y - 0.82, Q + 1.305), (x + 1.9, y + 0.82, Q + 1.305), (x - 1.9, y + 0.82, Q + 1.305)], C['mork'], (0, 0, 1))

def bygg_a():
    A = Acc('a_del'); rr = random.Random(24); T = S.T; ly = m('elementlys', (0.80, 0.82, 0.83), 0.35, 'jern', 0.01); fu = m('elementfuge', (0.55, 0.57, 0.58), 0.2); bl = m('elementblaa', (0.11, 0.19, 0.31), 0.35, 'jern', 0.015); tk = m('takgraa', (0.32, 0.34, 0.35), 0.25, 'plate', 0.02); pd = m('dorgraa', (0.72, 0.74, 0.75), 0.35); hv = m('staalhvit', (0.86, 0.87, 0.87), 0.35)
    x0, x1, y0, y1 = K.BLDG; h = 7.2; W2 = 6.0
    O = {'f': [('p', DX - x0, 0, DW, DH), ('l', 2.6, 0, 3.0, 3.1, pd), ('d', 19.0, 0.05, 1.05, 2.15, pd, (0.6, 0.8, 1.05), False)] + [('v', 21.9 + 1.55 * k, z, 1.45, 1.35, (1, 1)) for k in range(3) for z in (1.2, 4.35)], 'h': [('v', 1.4 + 1.55 * k, z, 1.45, 1.35, (1, 1)) for k in range(3) for z in (1.2, 4.35)] + [('d', 11.4, 3.9, 1.0, 2.1, pd, (0.5, 0.6, 1.2), False), ('l', 8.0, 0, 2.6, 2.8, pd)], 'b': [('l', 20.0, 0, 3.6, 3.8, pd), ('l', 14.0, 0, 3.6, 3.8, pd)] + [('v', 2.0 + 2.2 * k, 4.6, 1.6, 0.9, (2, 1)) for k in range(4)], 'v': [('v', 4.0 + 3.0 * k, 4.8, 2.2, 0.8, (3, 1)) for k in range(3)]}
    Vm, zr = hus(x0, x1, y0, y1, h, 1.3, 'x', 'elem', [ly, fu], ('fals', tk), bl, O, seed=51, sokkel=(0.75, C['sokkelgraa']), damp=0.80, lys=1.03, h=0.34, omr=bl, hjorne=bl, oh=0.3, og=0.25, cc=1.02, moss=0.0, renne=C['galv'])
    f, e = Vm['f'], Vm['h']; a = 21.9 - 0.85; flat_ = lambda w, s0, s1, z0, z1, mt, o=0.012: w.pl(A, s0, s1, Q + z0, Q + z1, o, mt)
    for w, s0, s1 in ((f, a, f.L - 0.12), (e, 0.12, 1.4 + 3.1 + 0.85)):               # the office end: a dark band round each row of windows
        for z in (1.2, 4.35): flat_(w, s0, s1, z - 0.24, z - 0.09, bl); flat_(w, s0, s1, z + 1.47, z + 1.64, bl); [flat_(w, c - 0.02, c + 0.02, z - 0.1, z + 1.47, bl) for c in (s0 + 0.02, s1 - 0.02)]
    for w in Vm.values(): w.box(A, 0.0, w.L, Q + h - 0.62, Q + h - 0.1, 0.0, 0.06, bl, ('+y',))
    baldakin(A, f, 9.4, 20.4, Q + DH + 0.35, 2.3, bl, C['galv'], False); f.box(A, 9.0, 17.0, Q + 5.62, Q + 6.42, 0.0, 0.10, bl, ('+y',)); tekst('FISKEMOTTAK', 0.86, C['hvit'], (DX, DY - 0.115, Q + 6.01)); baldakin(A, e, 6.5, 9.6, Q + 3.0, 1.4, bl, C['galv'])
    for s in (8.9, 20.8, 5.2): f.box(A, s - 0.22, s + 0.22, Q + 4.75, Q + 5.0, 0.0, 0.26, C['svart'], ('+y',)); f.box(A, s - 0.19, s + 0.19, Q + 4.73, Q + 4.75, 0.03, 0.24, C['lampe'])
    for s in (6.1, 20.6): nedlop(A, f, s, Q + h - 0.15, Q, C['galv'], 0.12, 0.42)
    skap(A, f, 7.1, Q + 0.9, 0.7, 1.1, 0.28, C['galv'], C['svart']); ror(A, f, 7.0, Q + 2.0, Q + 6.4, 0.06, 0.03, C['galv']); ror(A, f, 7.2, Q + 2.0, Q + 6.4, 0.06, 0.03, C['galv']); rist(A, f, 7.6, Q + 3.6, 1.0, 0.8, C['galv'], C['mork']); trapp(A, x1 + 0.12, 16.9 - 14 * 0.27, Q + 3.9)
    for x in (-21.0, -17.0): takting(A, x, 19.8, zr - 0.75, 2.6, 1.7, 1.0, 2)
    for x in (-9.0, -4.0): acyl(A, (x, 14.0, zr - 0.8), (x, 14.0, zr + 0.9), 0.3, lambda z: C['galv'], 10); acyl(A, (x, 14.0, zr + 0.9), (x, 14.0, zr + 1.05), 0.5, lambda z: C['galvd'], 10, r1=0.15)
    tau(A, [(x1 - 0.6, y1 - 1.0, zr - 1.1), (x1 - 0.6, y1 - 1.0, zr + 2.6)], 0.03, C['galv'], 5); [tau(A, [(x1 - 1.0 + 0.1 * k, y1 - 1.0, zr + 1.5 + 0.35 * k), (x1 - 0.2 - 0.1 * k, y1 - 1.0, zr + 1.5 + 0.35 * k)], 0.014, C['galv'], 4) for k in range(3)]
    # tubs in stacks, which is what stands on a quay of today
    for i, (x, y, n) in enumerate(((-18.9, 8.8, 4), (-17.6, 8.8, 4), (6.6, 12.4, 5), (7.9, 12.4, 5), (9.2, 12.4, 4), (6.6, 13.6, 4), (7.9, 13.6, 5), (10.5, 12.5, 2))): kartabel(T, x, y, 0.0, n, C['karb'] if i % 4 != 3 else C['karg'], rr, i % 3 == 0)
    kassestabel(T, -25.3, 8.4, 0.05, 7, KASSER(), rr); kassestabel(T, -23.9, 8.4, -0.04, 6, KASSER(), rr); B = Acc('a_cont'); container(B, (6.2, 20.9, Q), 'x', 'conth'); container(B, (6.2, 18.0, Q), 'x', 'contb'); S.boks(6.1, 12.4, 17.9, 23.4, Q, Q + 2.7); S.boks(5.9, 11.2, 11.8, 14.2, Q, Q + 4.0); S.ut(B, veggvaer(Q, Q + 4, 0.84, 1.03))
    palle(T, 24.6, 11.6, 9, rr)
    palle(T, 24.6, 12.7, 5, rr)
    slange(T, -22.0, 6.6, rr, C['taub']); slange(T, 5.0, 3.3, rr, C['tau_']); slange(T, 20.6, 3.0, rr, C['taub']); varebil(T, 14.9, 13.2, (0.86, 0.87, 0.87), 1); soppel(T, -1.0, 8.9, C['groennp']); tralle(T, -4.4, 9.2, 0.4)
    S.ut(A); silo(); return dict(sign=[-24.4, -20.6, Q + 3.35, Q + 5.25, -(DY - 0.07)])

def bygg_f():
    A = Acc('f_del'); rr = random.Random(25); T = S.T; pu = m('puss', (0.82, 0.81, 0.75), 0.12, 'betong', 0.03); pg = m('pussgraa', (0.56, 0.56, 0.53), 0.1, 'betong', 0.10); pb = m('stolpegraa', (0.44, 0.50, 0.52), 0.2); bl = m('annexblikk', (0.36, 0.47, 0.50), 0.25, 'blikk', 0.10); pp = m('papptak', (0.24, 0.24, 0.235), 0.08, 'asfalt', 0.0); pd = m('dorstaal', (0.60, 0.65, 0.66), 0.3); bd = m('dorblaa', (0.17, 0.30, 0.38), 0.3)
    x0, x1, y0, y1, h = -26.0, -4.7, DY, 23.4, 8.3; n = 9; W_ = x1 - x0; bw = (W_ - 0.9) / n
    ov = [('v', 0.45 + bw * (k + 0.5), 5.35, bw - 0.36, 1.65, (2, 3)) for k in range(n)]; un = [('v', 0.45 + bw * (k + 0.5), 1.35, bw - 0.36, 1.35, (2, 2)) for k in (0, 1, 7, 8)]
    Vm, _ = hus(x0, x1, y0, y1, h, 0, 'x', 'mur', [pu], None, None, {'f': ov + un + [('p', DX - x0, 0, DW, DH), ('l', 8.4, 0, 2.2, 2.9, pd), ('d', 16.6, 0.05, 1.1, 2.1, bd, None, False)], 'b': ov + [('l', 6.0, 0, 3.4, 3.8, pd), ('l', 12.0, 0, 3.4, 3.8, pd)], 'v': [('v', 0.9 + 1.95 * k, 5.35, 1.6, 1.65, (2, 3)) for k in range(6)] + [('v', 3.0, 1.35, 1.6, 1.35, (2, 2)), ('v', 9.0, 1.35, 1.6, 1.35, (2, 2))], 'h': [('v', 9.0, 5.35, 1.6, 1.65, (2, 3))]}, seed=61, sokkel=(0.7, pg), damp=0.80, lys=1.08, omr=C['ramme'])
    f = Vm['f']; flattak(x0 - 0.12, x1 + 0.12, y0 - 0.12, y1 + 0.12, Q + h, pp, pg, 0.42, 0.3, 61)
    for k in range(1, n): f.box(A, 0.45 + bw * k - 0.13, 0.45 + bw * k + 0.13, Q + 5.15, Q + 7.2, 0.0, 0.05, pb, ('+y',))          # the piers between the upper windows, painted
    f.box(A, 0.2, W_ - 0.2, Q + 5.02, Q + 5.18, 0.0, 0.14, pg, ('+y',)); f.box(A, 0.2, W_ - 0.2, Q + 7.12, Q + 7.26, 0.0, 0.10, pg, ('+y',)); baldakin(A, f, 6.6, 18.4, Q + DH + 0.14, 2.0, pg, pg, False, 0.2)
    for s in (7.2, 12.0 + 3.6, 17.8): tau(A, [f.P(s, Q + DH + 0.34, 1.8), f.P(s, Q + DH + 0.95, 0.02)], 0.03, C['rustj'], 5)
    # the letters on their frame along the roof's edge, and the plant's own word over the door
    fr = C['rustj']; tekst('FILETFABRIKK', 1.35, m('bokstrod', (0.62, 0.13, 0.10), 0.35), (-15.6, y0 + 0.35, Q + h + 1.45), ext=0.05)
    for z in (0.85, 1.95): beam(A, (-21.4, y0 + 0.47, Q + h + z), (-9.8, y0 + 0.47, Q + h + z), 0.05, 0.05, fr)
    for k in range(6): x = -21.2 + 11.2 * k / 5; beam(A, (x, y0 + 0.5, Q + h), (x, y0 + 0.5, Q + h + 2.05), 0.06, 0.06, fr, (0, 1, 0)); beam(A, (x, y0 + 1.7, Q + h + 0.1), (x, y0 + 0.5, Q + h + 1.6), 0.05, 0.05, fr, (1, 0, 0))
    f.box(A, 10.0, 16.0, Q + 4.78, Q + 5.02, 0.0, 0.05, pg, ('+y',)); f.box(A, 10.2, 15.8, Q + 3.0 + DH - 2.9, Q + 3.0 + DH - 2.9, 0, 0, pg) if False else None; tekst('FISKEMOTTAK', 0.62, C['bokstrod'], (DX, DY - 1.9, Q + DH + 0.62), ext=0.03); [beam(A, (DX - 2.6 + 1.3 * k, DY - 1.86, Q + DH + 0.3), (DX - 2.6 + 1.3 * k, DY - 1.86, Q + DH + 0.72), 0.03, 0.03, C['rustj'], (0, 1, 0)) for k in range(5)]
    # the stair tower with its tall band of glass; the sheet-clad annexe behind it; the chimney
    tx0, tx1, th = -4.7, 0.5, 11.6; Vt, _ = hus(tx0, tx1, y0 - 0.35, 16.6, th, 0, 'y', 'mur', [pu], None, None, {'f': [('v', 2.6, 3.1, 1.35, 7.2, (2, 9)), ('d', 2.6, 0.12, 1.35, 2.25, bd, (0.7, 1.1, 0.9), False)], 'h': [('v', 1.6 + 2.4 * i, z, 1.0, 1.2, (2, 2)) for i in range(2) for z in (1.4, 5.0, 8.4)], 'v': [('v', 2.0, 9.3, 1.0, 1.1, (2, 2))]}, seed=62, sokkel=(0.7, pg), damp=0.66, omr=C['ramme']); flattak(tx0 - 0.1, tx1 + 0.1, y0 - 0.45, 16.7, Q + th, pp, pg, 0.4, 0.3, 62)
    w = Vt['f']; baldakin(A, w, 1.5, 3.7, Q + 2.55, 1.1, pg, pg, False, 0.14); hus(tx0, tx1, 16.6, 23.4, 4.6, 0, 'y', 'mur', [bl], None, None, {'h': [('l', 3.4, 0, 2.8, 3.0, pd)]}, vegger='hb', seed=63, damp=0.7); flattak(tx0, tx1 + 0.08, 16.6, 23.45, Q + 4.6, pp, C['galvd'], 0.15, 0.12, 63)
    P = Acc('f_pipe'); cx, cy = -8.2, 20.4; R = lambda z, r: [(cx + math.cos(a) * r, cy + math.sin(a) * r, z) for a in [2 * math.pi * k / 18 for k in range(18)]]
    Z = [(h, 1.0), (h + 2.4, 0.95), (h + 2.42, 1.0), (h + 2.52, 1.0), (h + 2.54, 0.94), (h + 5.0, 0.88), (h + 5.02, 0.93), (h + 5.12, 0.93), (h + 5.14, 0.87), (h + 7.6, 0.81), (h + 7.8, 0.94), (h + 8.2, 0.94), (h + 8.2, 0.68), (h + 7.6, 0.66)]; rings(P, [R(Q + z, r) for z, r in Z], lambda i, k: C['galvd'] if i in (2, 6) else C['svart'] if i >= 12 else pg if i < 9 else m('pipetopp', (0.32, 0.31, 0.30), 0.1, 'betong', 0.2), False, True); [tau(P, [(cx - 0.95, cy + s, Q + h), (cx - 0.80, cy + s, Q + h + 8.2)], 0.02, C['rustj'], 4) for s in (-0.2, 0.2)]
    for k in range(22): t = k / 22; tau(P, [(cx - 0.98 + 0.17 * t, cy - 0.2, Q + h + 0.3 + 7.9 * t), (cx - 0.98 + 0.17 * t, cy + 0.2, Q + h + 0.3 + 7.9 * t)], 0.014, C['rustj'], 3)
    S.ut(P, veggvaer(Q + h, Q + h + 9, 0.9, 1.0, 0.7, 8, 0.3)); takting(A, -21.5, 18.5, Q + h, 2.4, 1.6, 1.0, 2); takting(A, -17.5, 18.5, Q + h, 2.4, 1.6, 1.0, 2); acyl(A, (-13.0, 17.0, Q + h), (-13.0, 17.0, Q + h + 1.5), 0.32, lambda z: C['rustj'], 10); acyl(A, (-13.0, 17.0, Q + h + 1.5), (-13.0, 17.0, Q + h + 1.7), 0.55, lambda z: C['galvd'], 10, r1=0.15)
    for s in (0.25, 18.9): nedlop(A, f, s, Q + h, Q, C['rustj'], 0.1, 0.1)
    for s in (6.9, 18.0): lampe(A, f, s, Q + 3.6, C['svart'], C['lampe'])
    skap(A, f, 19.6, Q + 0.9, 0.0001, 0.0001, 0.0001, C['galv'], C['svart']) if False else skap(A, Vt['f'], 0.6, Q + 1.0, 0.5, 0.8, 0.22, C['galvd'], C['svart']); ror(A, Vt['f'], 0.6, Q + 1.8, Q + 11.0, 0.06, 0.03, C['galvd'])
    # a transformer hut, the reefer, the tubs and the boxes of a plant with a hundred at work
    B = Acc('f_cont'); Vk, _ = hus(6.4, 9.4, 18.4, 21.6, 2.8, 0, 'y', 'mur', [pu], None, None, {'f': [('d', 1.5, 0.1, 1.2, 2.0, bd, None, False)], 'h': [('r', 1.6, 1.5, 1.2, 0.7)]}, seed=64, sokkel=(0.4, pg), damp=0.6); flattak(6.2, 9.6, 18.2, 21.8, Q + 2.8, pp, pg, 0.1, 0.12, 64); container(B, (5.9, 14.0, Q), 'x', 'conth'); S.boks(5.8, 12.1, 13.9, 16.5, Q, Q + 2.7); S.ut(B, veggvaer(Q, Q + 4, 0.8, 1.03))
    for i, (x, y, n_) in enumerate(((-18.9, 8.4, 3), (6.2, 12.3, 4), (7.5, 12.3, 4), (8.8, 12.3, 3), (10.1, 12.4, 3))): kartabel(T, x, y, 0.0, n_, C['karg'] if i % 2 else C['karb'], rr, i % 3 == 0)
    kassestabel(T, -25.3, 7.9, 0.05, 8, [C['kasseg'], C['kasser'], C['kasser']], rr); kassestabel(T, -23.9, 8.0, -0.04, 7, [C['kasser'], C['kasseg']], rr); kassestabel(T, -22.4, 8.1, 0.02, 4, [C['kasser']], rr)
    for x in (13.2, 13.85, 14.5): fat(T, x, 15.2, C['fat'] if x != 13.85 else C['rustj'])
    fat(T, 13.5, 15.8, C['fat']); palle(T, 24.6, 11.6, 8, rr); varebil(T, 14.8, 12.0, (0.55, 0.16, 0.12), 1); soppel(T, -1.2, 8.0, C['rustj']); slange(T, -21.6, 6.6, rr, C['gummi']); slange(T, 5.2, 3.3, rr, C['tau_']); slange(T, 20.6, 3.0, rr, C['taub']); tralle(T, -4.0, 8.4, 0.5)
    S.ut(A); silo(z1=Q + 11.8); return dict(sign=[-24.9, -21.1, Q + 2.88, Q + 4.78, -(DY - 0.09)])

def bygg_c():
    A = Acc('c_del'); rr = random.Random(26); T = S.T; ly = m('staalhvit', (0.84, 0.85, 0.85), 0.35, 'jern', 0.012); mk = m('elementmork', (0.20, 0.225, 0.24), 0.3, 'jern', 0.01); fu = m('elementfuge', (0.13, 0.145, 0.155), 0.2); fl = m('elementfugel', (0.60, 0.62, 0.63), 0.2); fr = m('fryselys', (0.89, 0.90, 0.90), 0.35, 'jern', 0.008); tl = K.C['band']; pd = m('dorgraa', (0.72, 0.74, 0.75), 0.35); pp = m('papptak', (0.34, 0.35, 0.35), 0.08, 'asfalt', 0.0); hv = m('listhvit', (0.86, 0.87, 0.87), 0.35)
    x0, x1, y0, y1 = K.BLDG; h = 9.8; ph = 3.3; ox = x1 - 7.6
    # below: dark panels with the doors; over them white ribbed steel; the glazed offices at the east end
    Vm, _ = hus(x0, ox, y0, y1, ph, 0, 'x', 'elem', [mk, fu], None, None, {'f': [('k', DX - x0, 0, DW, ph + 0.01), ('l', 2.75, 0, 3.2, 3.0, pd), ('d', 17.2, 0.05, 1.05, 2.15, pd, (0.6, 0.8, 1.05), False)], 'b': [('l', 3.5 + 4.6 * k, 0.9, 3.0, 2.3, pd) for k in range(4)], 'v': [('l', 3.4, 0, 3.0, 3.0, pd), ('l', 8.6, 0, 3.0, 3.0, pd)]}, vegger='fbv', seed=71, sokkel=(0.35, C['bet']), damp=0.82, omr=mk, cc=1.1)
    Vo, _ = hus(x0 - 0.12, ox, y0 - 0.12, y1 + 0.12, h, 0, 'x', 'staal', [ly], None, None, {'f': [('p', DX - x0 + 0.12, 0, DW, DH), ('v', 2.9, 6.6, 3.2, 0.9, (4, 1))], 'v': [('v', 4.5 + 4.0 * k, 6.6, 2.6, 0.9, (3, 1)) for k in range(2)]}, vegger='fbv', zb=ph, seed=72, damp=0.94, lys=1.03, omr=mk, cc=0.42)
    gl = m('glassfelt', (0.10, 0.13, 0.15), 0.9); Vk, _ = hus(ox, x1, y0 - 0.5, y1, h + 0.5, 0, 'x', 'elem', [mk, fu], None, None, {'f': [('v', 0.95 + 1.42 * k, z, 1.36, 2.1, (1, 1)) for k in range(5) for z in (4.1, 7.2)] + [('v', 0.95 + 1.42 * k, 0.55, 1.36, 2.4, (1, 1)) for k in (0, 1, 3, 4)] + [('d', 3.79, 0.05, 1.3, 2.9, C['svart'], (1.0, 2.3, 0.3), False)], 'h': [('v', 1.1 + 1.42 * k, z, 1.36, 2.1, (1, 1)) for k in range(4) for z in (0.75, 4.1, 7.2)] + [('l', 9.6, 0.9, 3.0, 2.5, pd), ('l', 12.6, 0.9, 2.0, 2.5, pd)]}, vegger='fhb', seed=73, sokkel=(0.35, C['bet']), damp=0.85, omr=mk, cc=1.05)
    flattak(x0 - 0.2, ox + 0.2, y0 - 0.2, y1 + 0.2, Q + h, pp, ly, 0.35, 0.2, 71); flattak(ox - 0.08, x1 + 0.08, y0 - 0.58, y1 + 0.08, Q + h + 0.5, pp, mk, 0.35, 0.2, 72); f, g, k_ = Vo['f'], Vm['f'], Vk['f']
    f.box(A, 0.0, f.L, Q + h - 1.3, Q + h - 0.62, 0.0, 0.05, tl, ('+y',)); Vo['v'].box(A, 0.0, Vo['v'].L, Q + h - 1.3, Q + h - 0.62, 0.0, 0.05, tl, ('+y',)); f.box(A, 0.0, f.L, Q + ph - 0.05, Q + ph + 0.10, 0.0, 0.05, fl, ('+y',)); k_.box(A, 0.9, k_.L - 0.5, Q + 3.1, Q + 3.3, 0.0, 0.9, tl)
    # the word on the wall, a canopy along the doors, the pipes that come out of the hall and up over the roof
    tekst('FISKEMOTTAK', 1.05, tl, (DX, y0 - 0.17, Q + 7.35)); baldakin(A, f, 8.8, 17.4, Q + DH + 0.3, 2.4, mk, C['galv'], False)
    for q, r in enumerate((0.11, 0.09, 0.09, 0.06)): s = 7.15 + 0.32 * q; tau(A, [f.P(s, Q + 3.8, -0.1), f.P(s, Q + 3.8, 0.22), f.P(s, Q + h + 0.7, 0.22), f.P(s, Q + h + 0.9, -0.1), f.P(s, Q + h + 0.9, -3.0 - 0.5 * q)], r, C['galv'] if q != 3 else C['gul'], 7)
    for z in (4.6, 6.4, 8.2): f.box(A, 6.95, 8.35, Q + z, Q + z + 0.06, 0.0, 0.34, C['galvd'])
    for s in (0.35, 18.5): nedlop(A, f, s, Q + h, Q, C['galv'], 0.12, 0.12)
    for s in (6.3, 17.9): f.box(A, s - 0.24, s + 0.24, Q + 5.6, Q + 5.9, 0.0, 0.3, C['svart'], ('+y',)); f.box(A, s - 0.2, s + 0.2, Q + 5.58, Q + 5.6, 0.03, 0.27, C['lampe'])
    # the cold store: a tall white box over the back of the hall, its units on the roof
    cx0, cx1, cy0, cy1, ch = -20.5, -6.0, 14.6, y1 - 0.3, 14.8; Vc, _ = hus(cx0, cx1, cy0, cy1, ch, 0, 'x', 'elem', [fr, fl], None, None, {}, zb=h, seed=74, damp=0.96, lys=1.02, cc=1.15); flattak(cx0, cx1, cy0, cy1, Q + ch, pp, fr, 0.4, 0.2, 74)
    for w in Vc.values(): w.box(A, 0.0, w.L, Q + ch - 1.3, Q + ch - 0.6, 0.0, 0.05, tl, ('+y',))
    for x in (-18.0, -13.5, -9.0): takting(A, x, 18.6, Q + ch, 3.4, 2.2, 1.3, 2)
    for x in (-23.5, -4.0): takting(A, x, 19.0, Q + h + (0.5 if x > -7 else 0), 2.4, 1.8, 1.0, 2)
    for z in (0.5, 1.0): tau(A, [(cx0 + 0.1, cy0 + 0.1, Q + ch + 0.4 + z), (cx1 - 0.1, cy0 + 0.1, Q + ch + 0.4 + z)], 0.02, C['galv'], 4)
    for k in range(8): x = cx0 + 0.1 + (cx1 - cx0 - 0.2) * k / 7; tau(A, [(x, cy0 + 0.1, Q + ch + 0.4), (x, cy0 + 0.1, Q + ch + 1.45)], 0.018, C['galv'], 4)
    tau(A, [(ox + 5.9, y0 + 1.2, Q + h + 0.5), (ox + 5.9, y0 + 1.2, Q + h + 5.2)], 0.035, C['galv'], 5); [tau(A, [(ox + 5.4 + 0.1 * k, y0 + 1.2, Q + h + 3.2 + 0.4 * k), (ox + 6.4 - 0.1 * k, y0 + 1.2, Q + h + 3.2 + 0.4 * k)], 0.014, C['galv'], 4) for k in range(4)]
    # the feed silo beside the ice, reefers two high, tubs by the hundred
    silo(8.2, 8.4, 1.55, Q + 4.0, Q + 11.0, False, ''); B = Acc('c_cont')
    for i, (x, y, z, k) in enumerate(((5.9, 20.9, 0, 'conth'), (5.9, 18.2, 0, 'conth'), (5.9, 20.9, 2.62, 'contb'))): container(B, (x, y, Q + z), 'x', k)
    S.boks(5.8, 12.1, 18.1, 23.4, Q, Q + 5.3); S.ut(B, veggvaer(Q, Q + 6, 0.84, 1.03))
    for i, (x, y, n) in enumerate(((-18.8, 8.7, 4), (-17.5, 8.7, 4), (6.4, 13.4, 5), (7.7, 13.4, 5), (9.0, 13.4, 5), (10.3, 13.4, 4), (6.4, 14.6, 5), (7.7, 14.6, 4), (9.0, 14.6, 5))): kartabel(T, x, y, 0.0, n, C['karb'] if i % 5 else C['karo'], rr, i % 4 == 0)
    S.boks(5.8, 11.0, 12.8, 15.2, Q, Q + 4.0); kassestabel(T, -25.3, 8.4, 0.05, 8, KASSER(), rr); kassestabel(T, -23.9, 8.4, -0.04, 7, KASSER(), rr); palle(T, 24.6, 11.6, 12, rr); palle(T, 24.6, 12.7, 9, rr)
    slange(T, -22.0, 6.6, rr, C['taub']); slange(T, 5.0, 3.3, rr, C['tau_']); slange(T, 20.6, 3.0, rr, C['taub']); varebil(T, 14.9, 13.4, (0.86, 0.87, 0.87), 1); soppel(T, 1.8, 13.0, C['groennp']); tralle(T, -4.4, 9.0 - 0.6, 0.4)
    S.ut(A); silo(); return dict(sign=[-25.2, -21.4, Q + 3.6, Q + 5.5, -(y0 - 0.12 - 0.08)])


# ---------- what moves: the crane, the forklift, the chute (each in the frame kaimottak.py gave it, which the game turns it in) ----------
CP = K.CR_PIV
def kasseprofil(A, y0, y1, w0, h0, w1, h1, x, z, mt, c=0.05):
    """a boom section: a box with its edges folded, from y0 to y1, tapering"""
    def R(y, w, h): return [(x + a, y, z + b) for a, b in ((-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c))]
    rings(A, [R(y0, w0, h0), R(y1, w1, h1)], lambda i, k: mt, True, True)

def kransokkel():
    A = Acc('kransokkel'); cx, cy = K.CRANE; g = K.C['crane']; acyl(A, (cx, cy, Q), (cx, cy, Q + 0.05), 0.78, lambda z: C['galvd'], 18); acyl(A, (cx, cy, Q + 0.05), (cx, cy, Q + 1.02), 0.36, lambda z: g, 16); acyl(A, (cx, cy, Q + 1.0), (cx, cy, Q + 1.1), 0.5, lambda z: g, 18)
    for k in range(8):
        a = 2 * math.pi * k / 8; u = V((math.cos(a), math.sin(a), 0)); c = V((cx, cy, Q)); A.poly([c + u * 0.35 + V((0, 0, 0.05)), c + u * 0.68 + V((0, 0, 0.05)), c + u * 0.35 + V((0, 0, 0.42))], g, (-u.y, u.x, 0)); A.poly([c + u * 0.35 + V((0, 0, 0.05)), c + u * 0.68 + V((0, 0, 0.05)), c + u * 0.35 + V((0, 0, 0.42))], g, (u.y, -u.x, 0)); e = c + V((math.cos(a + 0.39), math.sin(a + 0.39), 0)) * 0.66; acyl(A, e + V((0, 0, 0.05)), e + V((0, 0, 0.11)), 0.035, lambda z: C['rustj'], 6)
    S.ut(A, veggvaer(Q, Q + 1.4, 0.75, 1.03, 0.9, 12, 0.5))

def krandeler():
    """a quay crane worked by levers from the ground: the slewing column with its valves and hoses, the boom's heel on top, a folded-steel boom
    with its ram, the inner boom that runs out, the block and the hook"""
    cx, cy = K.CRANE; g = K.C['crane']; z = Q + 1.1; mo = C['svart']; H = Acc('kranhus'); ring = lambda A, zz, r, mt, n=18, h=0.06: acyl(A, (cx, cy, zz), (cx, cy, zz + h), r, lambda q: mt, n)
    ring(H, z, 0.47, mo, 18, 0.16); ring(H, z + 0.16, 0.5, g, 18, 0.06); [acyl(H, (cx + math.cos(a) * 0.44, cy + math.sin(a) * 0.44, z + 0.22), (cx + math.cos(a) * 0.44, cy + math.sin(a) * 0.44, z + 0.26), 0.025, lambda q: C['galvd'], 5) for a in [2 * math.pi * k / 10 for k in range(10)]]
    R = lambda zz, w, d: [(cx + a * w, cy + b * d, zz) for a, b in ((-0.6, -1), (0.6, -1), (1, -0.6), (1, 0.6), (0.6, 1), (-0.6, 1), (-1, 0.6), (-1, -0.6))]; rings(H, [R(z + 0.22, 0.34, 0.34), R(z + 0.8, 0.27, 0.29), R(CP - 0.24, 0.25, 0.27)], lambda i, k: g)
    for s in (-1, 1): rings(H, [[(cx + s * q, cy + y, CP + zz) for y, zz in ((-0.24, -0.5), (0.26, -0.5), (0.2, 0.1), (0.1, 0.22), (-0.1, 0.22), (-0.2, 0.1))] for q in (0.215, 0.25)], lambda i, k: g)
    acyl(H, (cx - 0.31, cy, CP), (cx + 0.31, cy, CP), 0.07, lambda q: C['galvd'], 10); abox(H, cx - 0.11, cx + 0.11, cy - 0.46, cy - 0.2, CP - 1.5, CP - 1.3, g)
    abox(H, cx - 0.2, cx + 0.2, cy + 0.27, cy + 0.47, z + 0.55, z + 1.05, mo); abox(H, cx + 0.29, cx + 0.52, cy - 0.14, cy + 0.2, z + 0.5, z + 0.86, g); abox(H, cx + 0.27, cx + 0.54, cy - 0.16, cy + 0.22, z + 0.86, z + 0.9, C['galvd'])
    for k in range(4): tau(H, [(cx + 0.40, cy - 0.08 + 0.09 * k, z + 0.9), (cx + 0.40 + 0.02 * (k % 2), cy - 0.08 + 0.09 * k, z + 1.1)], 0.011, C['galvd'], 4); obox(H, (cx + 0.41, cy - 0.08 + 0.09 * k, z + 1.12), (0.02, 0, 0), (0, 0.02, 0), (0, 0, 0.025), C['rodt'])
    for k, dx in enumerate((-0.13, -0.045, 0.045, 0.13)): tau(H, [(cx + dx, cy + 0.38, z + 1.05), (cx + dx * 1.1, cy + 0.46, CP - 0.45), (cx + dx * 1.3, cy + 0.42, CP + 0.02), (cx + dx * 1.2, cy + 0.12, CP + 0.29)], 0.017, C['gummi'], 5)
    abox(H, cx - 0.255, cx - 0.25, cy - 0.1, cy + 0.12, z + 0.95, z + 1.15, C['hvit'], ()); house = H.done(35, veggvaer(z, CP + 0.4, 0.85, 1.03, 0.95, 13, 0.4)); house.name = 'CR_HOUSE'
    B = Acc('bom1'); kasseprofil(B, cy + 0.26, cy - 2.3, 0.16, 0.20, 0.165, 0.27, cx, CP + 0.01, g); kasseprofil(B, cy - 2.3, cy - 4.85, 0.165, 0.27, 0.15, 0.185, cx, CP + 0.01, g); kasseprofil(B, cy - 4.72, cy - 4.9, 0.175, 0.21, 0.175, 0.21, cx, CP + 0.01, g, 0.03)
    acyl(B, (cx, cy - 0.33, CP - 1.38), (cx, cy - 1.30, CP - 0.86), 0.085, lambda q: g, 12); acyl(B, (cx, cy - 1.26, CP - 0.88), (cx, cy - 2.15, CP - 0.40), 0.05, lambda q: C['galv'], 10); [abox(B, cx + s * 0.09 - 0.015, cx + s * 0.09 + 0.015, cy - 2.35, cy - 1.95, CP - 0.48, CP - 0.2, g) for s in (-1, 1)]; acyl(B, (cx - 0.13, cy - 2.15, CP - 0.40), (cx + 0.13, cy - 2.15, CP - 0.40), 0.035, lambda q: C['galvd'], 7)
    for s in (0.185, 0.215): tau(B, [(cx + s, cy + 0.1, CP + 0.16), (cx + s, cy - 1.6, CP + 0.13), (cx + s, cy - 3.2, CP + 0.12), (cx + s, cy - 4.6, CP + 0.10)], 0.014, C['gummi'], 4)
    for y in (-1.0, -2.3, -3.6): abox(B, cx + 0.16, cx + 0.24, cy + y - 0.03, cy + y + 0.03, CP + 0.07, CP + 0.2, C['galvd'])
    for k in range(4): abox(B, cx - 0.178, cx - 0.175, cy - 4.88 + 0.045 * k, cy - 4.86 + 0.045 * k, CP - 0.15, CP + 0.17, C['gul'] if k % 2 else mo)
    b1 = B.done(35, veggvaer(CP - 1.0, CP + 1.0, 0.95, 1.02, 0.95, 14, 0.3)); b1.name = 'CR_BOOM1'; E = Acc('bom2'); kasseprofil(E, cy, cy - 4.9, 0.115, 0.145, 0.115, 0.145, cx, CP, C['galv'], 0.025)
    for s in (-1, 1): abox(E, cx + s * 0.115 - 0.012, cx + s * 0.115 + 0.012, cy - 5.12, cy - 4.8, CP - 0.17, CP + 0.17, g)
    acyl(E, (cx - 0.08, cy - 4.98, CP), (cx + 0.08, cy - 4.98, CP), 0.15, lambda q: mo, 14); acyl(E, (cx - 0.14, cy - 4.98, CP), (cx + 0.14, cy - 4.98, CP), 0.04, lambda q: C['galvd'], 8); b2 = E.done(); b2.name = 'CR_BOOM2'
    K_ = Acc('krok'); rings(K_, [[(cx + q, cy + math.cos(a) * 0.12, -0.17 + math.sin(a) * 0.17) for a in [2 * math.pi * i / 12 for i in range(12)]] for q in (-0.07, 0.07)], lambda i, k: g); abox(K_, cx - 0.045, cx + 0.045, cy - 0.045, cy + 0.045, -0.44, -0.3, C['galvd']); atorus(K_, (cx, cy, -0.56), (1, 0, 0), 0.105, 0.028, lambda a: mo, 14, 6, -2.4, 2.2); acyl(K_, (cx - 0.09, cy, -0.17), (cx + 0.09, cy, -0.17), 0.05, lambda q: C['galvd'], 8)
    hk = K_.done(); hk.name = 'CR_HOOK'; return house, b1, b2, hk

def truckdeler():
    """a counterbalance forklift, the seat and the wheel where the game's driver sits: the cast weight at the back with the gas bottle on it, the
    guard over the seat, the mast with its rams and chains; the carriage with the forks is its own part"""
    x, y = K.TRUCK_AT; z = Q; g = K.C['truck']; d = C['svart']; A = Acc('truck')
    for wx, wy, r, w_ in ((-0.52, 0.47, 0.33, 0.13), (0.52, 0.47, 0.33, 0.13), (-0.47, -0.86, 0.26, 0.10), (0.47, -0.86, 0.26, 0.10)):
        s = 1 if wx > 0 else -1; P = lambda q, rr_: [(x + wx + s * q, y + wy + math.cos(a) * rr_, z + r + math.sin(a) * rr_) for a in [2 * math.pi * k / 16 for k in range(16)]]; rings(A, [P(-w_, r * 0.9), P(-w_ * 0.7, r), P(w_ * 0.7, r), P(w_, r * 0.9), P(w_, r * 0.62)], lambda i, k: C['dekk_'], True, False); rings(A, [P(w_, r * 0.62), P(w_ * 0.5, r * 0.5), P(w_ * 0.5, r * 0.2), P(w_ * 0.95, r * 0.18)], lambda i, k: C['karg'], False, True)
    prof = lambda s: [(x + s, y + a, z + b) for a, b in ((0.74, 0.30), (0.74, 0.62), (0.30, 0.66), (0.10, 0.98), (-0.85, 1.0), (-0.85, 0.30))]; rings(A, [prof(-0.40), prof(0.40)], lambda i, k: g, True, True)
    for s in (-1, 1):                                              # the wings over the front wheels, the step between
        rings(A, [[(x + s * q, y + 0.47 + math.cos(a) * r, z + 0.33 + math.sin(a) * r) for a, r in [(math.radians(t), rr_) for rr_ in (0.38, 0.42) for t in (range(20, 200, 30) if rr_ < 0.4 else range(170, -10, -30))]] for q in (0.38, 0.62)], lambda i, k: g); abox(A, x + s * 0.5 - 0.1, x + s * 0.5 + 0.1, y - 0.42, y + 0.02, z + 0.34, z + 0.38, d)
    bk = lambda w, zz, y0, y1: [(x - w, y + y0, z + zz), (x + w, y + y0, z + zz), (x + w, y + y1 + 0.14, z + zz), (x + w - 0.16, y + y1, z + zz), (x - w + 0.16, y + y1, z + zz), (x - w, y + y1 + 0.14, z + zz)]
    rings(A, [bk(0.53, 0.26, -0.80, -1.34), bk(0.55, 0.36, -0.80, -1.40), bk(0.55, 0.86, -0.80, -1.40), bk(0.50, 1.04, -0.78, -1.26), bk(0.48, 1.06, -0.76, -1.20)], lambda i, k: g if i > 0 else d); abox(A, x - 0.36, x + 0.36, y - 1.415, y - 1.39, z + 0.50, z + 0.62, d); [abox(A, x + s * 0.42 - 0.05, x + s * 0.42 + 0.05, y - 1.40, y - 1.36, z + 0.72, z + 0.82, C['rodt']) for s in (-1, 1)]
    acyl(A, (x - 0.36, y - 1.05, z + 1.21), (x + 0.36, y - 1.05, z + 1.21), 0.15, lambda q: C['karh'], 12); [acyl(A, (x + s * 0.3 - 0.02, y - 1.05, z + 1.21), (x + s * 0.3 + 0.02, y - 1.05, z + 1.21), 0.16, lambda q: d, 12) for s in (-0.7, 0.7)]
    abox(A, x - 0.25, x + 0.25, y - 0.74, y - 0.24, z + 1.0, z + 1.12, d); obox(A, (x, y - 0.76, z + 1.36), (0.24, 0, 0), (0, 0.045, -0.01), (0, 0.05, 0.25), d); tau(A, [(x, y + 0.36, z + 0.70), (x, y + 0.20, z + 1.32)], 0.03, d, 6); atorus(A, (x, y + 0.18, z + 1.36), (0, -0.4, 0.92), 0.16, 0.018, lambda a: d, 14, 5); abox(A, x - 0.36, x + 0.36, y + 0.26, y + 0.40, z + 0.62, z + 1.02, d)
    for s in (-1, 1):
        tau(A, [(x + s * 0.46, y + 0.52, z + 0.70), (x + s * 0.44, y + 0.38, z + 2.12), (x + s * 0.44, y - 0.86, z + 2.14), (x + s * 0.44, y - 0.98, z + 1.02)], 0.034, d, 6); abox(A, x + s * 0.40 - 0.07, x + s * 0.40 + 0.07, y + 0.42, y + 0.50, z + 1.92, z + 2.06, C['lampe'])
        abox(A, x + s * 0.36 - 0.045, x + s * 0.36 + 0.045, y + 0.76, y + 0.80, z + 0.10, z + 2.28, d); abox(A, x + s * 0.40 - 0.012, x + s * 0.40 + 0.012, y + 0.76, y + 0.90, z + 0.10, z + 2.28, d); acyl(A, (x + s * 0.24, y + 0.82, z + 0.2), (x + s * 0.24, y + 0.82, z + 2.1), 0.032, lambda q: C['galvd'] if q > 1.2 + z else d, 7); tau(A, [(x + s * 0.12, y + 0.86, z + 0.5), (x + s * 0.12, y + 0.86, z + 2.2)], 0.014, C['rustj'], 4)
    for k in range(7): abox(A, x - 0.44, x + 0.44, y - 0.78 + 0.18 * k, y - 0.74 + 0.18 * k, z + 2.12, z + 2.16, d)
    for zz in (0.14, 1.2, 2.2): abox(A, x - 0.40, x + 0.40, y + 0.77, y + 0.83, z + zz, z + zz + 0.09, d)
    b = A.done(35, veggvaer(z, z + 3.0, 0.72, 1.02, 1.0, 15, 0.3)); b.name = 'TRUCK'; F = Acc('gafler')
    for zz in (0.22, 0.86): abox(F, x - 0.46, x + 0.46, y + 0.91, y + 0.97, z + zz, z + zz + 0.10, d)
    for k in range(6): abox(F, x - 0.42 + 0.16 * k, x - 0.38 + 0.16 * k, y + 0.92, y + 0.95, z + 0.96, z + 1.32, d)
    abox(F, x - 0.44, x + 0.44, y + 0.92, y + 0.95, z + 1.30, z + 1.34, d)
    for s in (-0.28, 0.28): abox(F, x + s - 0.05, x + s + 0.05, y + 0.97, y + 1.02, z + 0.10, z + 0.98, C['galvd']); rings(F, [[(x + s - 0.05, y + a, z + 0.10), (x + s + 0.05, y + a, z + 0.10), (x + s + 0.05, y + a, z + b_), (x + s - 0.05, y + a, z + b_)] for a, b_ in ((0.98, 0.155), (1.6, 0.14), (2.1, 0.112))], lambda i, k: C['galvd'])
    f = F.done(); f.name = 'TRUCK_FORKS'; return b, f

def sjakt():
    """the ice chute: a tube with its flanges, a mast and stays that carry it, the hose at its end; it turns about the ice house's middle"""
    A = Acc('sjakt'); L_ = K.CHUTE_L; z0, z1 = CZ, CZ - 1.6; P = lambda t: V((SX, SY - L_ * t, z0 + (z1 - z0) * t)); g = C['galv']; acyl(A, P(0.0), P(1.0), 0.19, lambda z: g, 12)
    for t in (0.06, 0.29, 0.52, 0.75, 0.985): acyl(A, P(t - 0.004), P(t + 0.004), 0.255, lambda z: C['galvd'], 12)
    top = V((SX, SY - 0.35, z0 + 0.95)); [tau(A, [top + V((s * 0.05, 0, 0)), P(t) + V((s * 0.12, 0, 0.2))], 0.014, C['galvd'], 4) for s in (-1, 1) for t in (0.4, 0.8)]; tau(A, [P(0.02), top], 0.05, C['galvd'], 6)
    abox(A, SX - 0.2, SX + 0.2, SY + 0.05, SY + 0.6, z0 - 0.2, z0 + 0.2, C['band'], ()); acyl(A, (SX, SY + 0.6, z0), (SX, SY + 0.85, z0), 0.14, lambda z: C['band'], 12); e = P(1.0); R = lambda z, r: [(e.x + math.cos(a) * r, e.y + math.sin(a) * r, z) for a in [2 * math.pi * k / 12 for k in range(12)]]
    rings(A, [R(z1 + 0.22, 0.2), R(z1 - 0.2, 0.2)] + [R(z1 - 0.2 - 0.11 * k, 0.215 if k % 2 else 0.18) for k in range(1, 11)], lambda i, k: g if i < 1 else C['gummi']); o = A.done(); o.name = 'CHUTE'; return o


# ---------- the simple version, from afar ----------
def enkel():
    """what is drawn from a kilometre off: the blocks and roofs in their colours"""
    A = Acc('enkel'); c = lambda k, rgb: m('e_' + k, rgb, 0.15)
    def H(x0, x1, y0, y1, ze, rise, akse, w, t):
        abox(A, x0, x1, y0, y1, Q, Q + ze, w, ('-z',)); e, r = Q + ze, Q + ze + rise
        if not rise: abox(A, x0, x1, y0, y1, e, e + 0.3, t, ('-z',)); return
        if akse == 'y': P = lambda s, d, z: V((s, d, z)); cx = (x0 + x1) / 2; o = 0.3; G = [[(x0 - o, y - 0.0, e - o * rise / (cx - x0)), (cx, y, r), (x1 + o, y, e - o * rise / (cx - x0))] for y in (y0 - o, y1 + o)]; tri = [[(x0, y, e), (cx, y, r), (x1, y, e)] for y in (y0, y1)]; nn = [(0, -1, 0), (0, 1, 0)]
        else: cy = (y0 + y1) / 2; o = 0.3; G = [[(x, y0 - o, e - o * rise / (cy - y0)), (x, cy, r), (x, y1 + o, e - o * rise / (cy - y0))] for x in (x0 - o, x1 + o)]; tri = [[(x, y0, e), (x, cy, r), (x, y1, e)] for x in (x0, x1)]; nn = [(-1, 0, 0), (1, 0, 0)]
        for k in range(2): A.poly([G[0][k], G[1][k], G[1][k + 1], G[0][k + 1]], t, (0, 0, 1)); A.poly(tri[k], w, nn[k])
    hv, ro, gr, ok = c('hvit', (0.80, 0.80, 0.75)), c('rod', (0.46, 0.13, 0.095)), c('graa', (0.47, 0.45, 0.41)), c('oker', (0.68, 0.47, 0.19)); tg, tr = c('takgraa', (0.38, 0.38, 0.365)), c('takrust', (0.37, 0.27, 0.23)); ds = K.C['door']
    dor_ = lambda y=DY, h=DH: abox(A, DX - DW / 2, DX + DW / 2, y - 0.03, y, Q, Q + h, ds, ('+y',))
    vin = lambda xs, z, b, h, y=DY: [abox(A, x - b / 2, x + b / 2, y - 0.03, y, Q + z, Q + z + h, C['mork'], ('+y',)) for x in xs]
    if LOOK == 'd': H(-19.5, -6.5, DY, 22.5, 4.95, 4.35, 'y', hv, tg); H(-6.5, 0.4, 11.6, 21.0, 3.2, 0.5, 'y', ro, tr); H(-26.2, -20.3, 12.4, 20, 2.75, 2.2, 'y', ro, tr); H(6.2, 12, 13.4, 21.2, 2.7, 2.1, 'y', gr, tr); dor_(); vin((-17.2, -8.8), 1.25, 1.0, 1.25); vin((-16.6, -13, -9.4), 4.75, 1.0, 1.4)
    if LOOK == 'b': H(-26.1, -17.7, DY, 23.5, 5.7, 4.5, 'y', ro, c('skifer', (0.30, 0.305, 0.31))); H(-17.4, -8.6, DY, 23.5, 6.1, 4.7, 'y', hv, tg); H(-8.3, 0.4, DY + 0.3, 23, 5.2, 4.4, 'y', ok, c('tegl', (0.42, 0.21, 0.15))); H(5.8, 12.6, 14, 22, 3.0, 2.3, 'y', gr, tr); dor_(); vin((-24.7, -19.1, -16.05, -9.95), 1.2, 1.0, 1.3); vin((-24.4, -21.9, -19.4), 5.75, 0.95, 1.4); vin((-15.5, -13, -10.5), 5.0, 1.0, 1.4); vin((-4.3, -1.4), 1.2, 1.0, 1.3, DY + 0.3); vin((-6.6, -3.95, -1.3), 4.1, 1.0, 1.4, DY + 0.3)
    if LOOK == 'e': st = c('staal', (0.23, 0.26, 0.28)); H(-19.5, -4.6, DY, 22.5, 5.6, 1.6, 'y', st, c('staaltak', (0.30, 0.32, 0.33))); dor_(); vin((-17.4, -7.3), 1.2, 2.3, 1.1); cw = c('cont', (0.80, 0.81, 0.80)); H(-26.6, -20.5, 11.2, 13.6, 5.0, 0, 'x', cw, cw); H(-26.6, -20.5, 13.9, 16.3, 2.3, 0, 'x', c('contb', (0.13, 0.27, 0.42)), c('contb', (0.13, 0.27, 0.42))); H(6.4, 12.5, 18.8, 21.2, 2.3, 0, 'x', c('contr', (0.45, 0.17, 0.11)), c('contr', (0.45, 0.17, 0.11)))
    if LOOK == 'a': ly, bl = c('lys', (0.78, 0.80, 0.81)), c('blaa', (0.11, 0.19, 0.31)); x0, x1, y0, y1 = K.BLDG; H(x0, x1, y0, y1, 7.2, 1.3, 'x', ly, c('takg', (0.32, 0.34, 0.35))); abox(A, x0 - 0.07, x1 + 0.07, y0 - 0.07, y1 + 0.07, Q + 6.55, Q + 7.1, bl); abox(A, -17, -9, y0 - 0.1, y0, Q + 5.6, Q + 6.4, bl); dor_(); [abox(A, -5, 0.4, y0 - 0.05, y0, Q + z, Q + z + 1.7, C['mork']) for z in (1.1, 4.25)]; H(6.2, 12.3, 18, 23.3, 2.4, 0, 'x', c('cont', (0.80, 0.81, 0.80)), c('cont', (0.80, 0.81, 0.80)))
    if LOOK == 'f': pu, pp = c('puss', (0.76, 0.75, 0.69)), c('papp', (0.24, 0.24, 0.235)); H(-26, -4.7, DY, 23.4, 8.3, 0, 'x', pu, pp); H(-4.7, 0.5, DY - 0.35, 16.6, 11.6, 0, 'x', pu, pp); H(-4.7, 0.5, 16.6, 23.4, 4.6, 0, 'x', c('annex', (0.36, 0.47, 0.50)), pp); abox(A, -25.4, -5.3, DY - 0.04, DY, Q + 5.35, Q + 7.0, C['mork']); abox(A, -2.8, -1.4, DY - 0.39, DY - 0.35, Q + 3.1, Q + 10.3, C['mork']); dor_(); acyl(A, (-8.2, 20.4, Q + 8.3), (-8.2, 20.4, Q + 16.5), 0.95, lambda z: c('pipe', (0.52, 0.52, 0.49)), 10, r1=0.8); abox(A, -20.6, -10.6, DY + 0.3, DY + 0.36, Q + 9.2, Q + 10.3, m('bokstrod', (0.62, 0.13, 0.10), 0.35))
    if LOOK == 'c': ly, mk, tl = c('lys', (0.82, 0.83, 0.83)), c('mork', (0.20, 0.225, 0.24)), K.C['band']; x0, x1, y0, y1 = K.BLDG; ox = x1 - 7.6; H(x0, ox, y0, y1, 9.8, 0, 'x', ly, c('papp', (0.33, 0.34, 0.34))); abox(A, x0 - 0.05, ox, y0 - 0.05, y1 + 0.05, Q, Q + 3.3, mk); H(ox, x1, y0 - 0.5, y1, 10.3, 0, 'x', mk, mk); [abox(A, ox + 0.3, x1 - 0.3, y0 - 0.55, y0 - 0.5, Q + z, Q + z + 2.1, C['ruteglass']) for z in (0.6, 4.1, 7.2)]; H(-20.5, -6, 14.6, y1 - 0.3, 14.8, 0, 'x', c('frys', (0.87, 0.88, 0.88)), c('papp', (0.33, 0.34, 0.34))); abox(A, -20.56, -5.94, 14.54, y1 - 0.24, Q + 13.5, Q + 14.2, tl); abox(A, x0 - 0.17, ox, y0 - 0.17, y0 - 0.1, Q + 8.5, Q + 9.2, tl); dor_(DY - 0.12); H(5.9, 12, 18.2, 23.3, 3.6, 0, 'x', ly, ly); acyl(A, (8.2, 8.4, Q + 3), (8.2, 8.4, Q + 11.0), 1.55, lambda z: C['siloplate'], 10)
    if LOOK in 'db': abox(A, SX - 1.65, SX + 1.65, SY - 1.65, SY + 1.65, Q + 6.5, Q + 9.6, hv if LOOK == 'b' else ro); [beam(A, (SX + a * 1.6, SY + b * 1.6, Q), (SX + a * 1.5, SY + b * 1.5, Q + 6.5), 0.26, 0.26, C['bjelke'], (0, 1, 0)) for a in (-1, 1) for b in (-1, 1)]
    elif LOOK == 'e': abox(A, SX - 1.2, SX + 1.2, SY - 2.4, SY + 3.6, Q + 6.4, Q + 9.0, c('cont', (0.80, 0.81, 0.80))); [beam(A, (SX + a * 1.1, SY + b, Q), (SX + a * 1.1, SY + b, Q + 6.4), 0.18, 0.18, C['galv'], (0, 1, 0)) for a in (-1, 1) for b in (-2.3, 3.5)]
    else: acyl(A, (SX, SY, Q + 6.1), (SX, SY, Q + (11.8 if LOOK == 'f' else 13.0)), 2.0, lambda z: C['siloplate'], 12); [acyl(A, (SX + a * 1.48, SY + b * 1.48, Q), (SX + a * 1.48, SY + b * 1.48, Q + 7.0), 0.14, lambda z: C['galv'], 5) for a in (-1, 1) for b in (-1, 1)]
    tx, ty = K.TANK; acyl(A, (tx - 4.8, ty, Q + 2.2), (tx + 4.8, ty, Q + 2.2), 1.33, lambda z: K.C['tank'], 10); S.ut(A)


# ---------- what the game paints: the colours that differ from place to place, and the snow ----------
# Zone 4, 5 and 6 are the parts of a plant that are painted in a colour of their own; FARGEVALG is the colours a place may have them in (None:
# as built here), each as [zone 4, zone 5, zone 6]. The game multiplies the baked colour with new / built (view3d/07-harbour-unit.js unitBody),
# so the weather on it stays. Zone 2 takes snow where it faces up: every roof, and whatever else lies higher than a man's head.
SONER = {'d': {4: ('hvitbord', 'e_hvit'), 5: ('rodbord', 'isbord', 'e_rod')}, 'b': {4: ('rodbord', 'e_rod'), 5: ('hvitbord', 'e_hvit'), 6: ('okerbord', 'e_oker')}, 'e': {4: ('staalgraa', 'e_staal')},
         'a': {4: ('elementlys', 'e_lys'), 5: ('elementblaa', 'e_blaa')}, 'f': {4: ('puss', 'e_puss'), 5: ('dorblaa', 'stolpegraa', 'annexblikk', 'e_annex')}, 'c': {4: ('elementmork', 'e_mork'), 5: ('band',)}}
BYGD = {'d': [(0.86, 0.855, 0.81), (0.49, 0.135, 0.095)], 'b': [(0.50, 0.135, 0.095), (0.86, 0.855, 0.81), (0.74, 0.52, 0.21)], 'e': [(0.235, 0.265, 0.285)], 'a': [(0.80, 0.82, 0.83), (0.11, 0.19, 0.31)], 'f': [(0.80, 0.79, 0.73), (0.30, 0.41, 0.46)], 'c': [(0.20, 0.225, 0.24), (0.05, 0.36, 0.38)]}
HVIT, ROD, OKER, GRAA, GRONN = (0.86, 0.855, 0.81), (0.49, 0.135, 0.095), (0.74, 0.52, 0.21), (0.52, 0.50, 0.46), (0.25, 0.36, 0.28)
FARGEVALG = {'d': [[None, None], [ROD, HVIT], [OKER, ROD], [HVIT, GRAA], [ROD, GRAA]], 'b': [[None, None, None], [HVIT, OKER, ROD], [OKER, ROD, HVIT], [ROD, HVIT, GRAA], [HVIT, ROD, GRONN]],
             'e': [[None], [(0.42, 0.115, 0.085)], [(0.70, 0.72, 0.73)], [(0.13, 0.24, 0.36)], [(0.20, 0.31, 0.25)]], 'a': [[None, None], [None, (0.44, 0.11, 0.09)], [(0.74, 0.76, 0.76), (0.10, 0.29, 0.22)], [(0.82, 0.80, 0.73), (0.20, 0.21, 0.22)]],
             'f': [[None, None], [(0.80, 0.72, 0.52), (0.33, 0.35, 0.34)], [(0.68, 0.74, 0.68), (0.24, 0.37, 0.31)], [(0.76, 0.76, 0.75), (0.46, 0.20, 0.16)]], 'c': [[None, None], [(0.13, 0.20, 0.31), (0.12, 0.33, 0.58)], [(0.23, 0.225, 0.22), (0.55, 0.13, 0.10)], [(0.52, 0.55, 0.56), (0.10, 0.36, 0.24)]]}
def soner(objs):
    up, low = {}, set()
    for o in objs:
        me = o.data
        for p in me.polygons:
            if p.normal.z < 0.35 or not me.materials: continue
            mt = me.materials[p.material_index]; z = p.center.z
            if z > Q + 1.9: up[mt.name] = up.get(mt.name, 0) + p.area
            elif p.area > 0.5: low.add(mt.name)
    for o in objs:
        for mt in o.data.materials:
            if mt is None or mt.get('zone'): continue
            k = mt.name.split('.')[0]; z = next((q for q, ks in SONER[LOOK].items() if any(k == n or (k.startswith(n) and k[len(n):].isdigit()) for n in ks)), 0); mt['zone'] = z or (2 if up.get(mt.name, 0) > 0.05 and mt.name not in low else 0)
    if 'tell' in sys.argv: print('snø:', ' '.join(sorted({mt.name for o in objs for mt in o.data.materials if mt and mt['zone'] == 2}))); print('oppe, uten snø:', ' '.join(sorted(k for k in up if k in low)))

# ---------- all of it ----------
KAI = {'d': ('pel', 'tre'), 'b': ('pel', 'tre'), 'e': ('bet', 'bet'), 'a': ('spunt', 'asf'), 'f': ('bet', 'asf'), 'c': ('spunt', 'asf')}
def build(fine=True):
    global S, INFO
    S = Sett(); kai(*KAI[LOOK], fine)
    if fine: INFO = {'d': bygg_d, 'b': bygg_b, 'e': bygg_e, 'a': bygg_a, 'f': bygg_f, 'c': bygg_c}[LOOK](); stolper(True, **GAMLE, vegg=VEGGLAMPE[LOOK]) if LOOK in 'db' else stolper(False); bunkers(); S.ut(S.T); kransokkel(); INFO['sol'] = S.sol; soner(S.o)
    else: enkel(); soner(S.o); return S.o + K.crane_pedestal(), [box('noglass', 0, 0.01, 0, 0.01, -50, -49.99, C['ruteglass'])]
    return S.o, [S.Gl.done()]

def vingeobj(fine):
    global S
    gem = S; S = Sett(); vinge(*KAI[LOOK], fine); o = join(S.o, 'VINGE' if fine else 'VINGE1'); S = gem; return o

def anchors():
    A = K.anchors(); G = lambda x, y, z=Q: [round(v, 3) for v in K.to_game((x, y, z))]
    A['door'] = {'top': G(DX, DY, Q + DH), 'w': DW, 'h': DH}; A['sign'] = [round(v, 3) for v in INFO['sign']]; A['solids'] = [A['solids'][0]] + INFO['sol']
    if LOOK in 'db': A['lamps'] = [G(*q) for q in lampepos(GAMLE['P'], VEGGLAMPE[LOOK])]
    A['vinge'] = {'E': HL2, 'bollards': [G(s * x, 0.5, Q + 0.55) for s in (-1, 1) for x in (31.5, 37.2)]}   # the longer quay's own bollards
    A['farger'] = [[None if c is None else [round(c[i] / BYGD[LOOK][k][i], 3) for i in range(3)] for k, c in enumerate(v)] for v in FARGEVALG[LOOK]]; return A

SHOTS = {'lang': ((26.0, -62.0, 13.0), (0.0, 8.0, 3.0), 30), 'lang_v': ((-46.0, -20.0, 7.0), (-30.0, 6.0, 2.5), 28), 'lang_o': ((46.0, -20.0, 7.0), (30.0, 6.0, 2.5), 28), 'sea3q': ((34.0, -42.0, 13.0), (-3.0, 8.0, 3.5), 30), 'sea15': ((-2.0, -17.0, 3.6), (-9.0, 8.0, 5.0), 24), 'front': ((-6.0, -46.0, 5.0), (-6.0, 8.0, 4.5), 34), 'west': ((-40.0, -26.0, 7.0), (-10.0, 8.0, 4.0), 30), 'quay': ((3.6, 2.2, Q + 1.7), (-15.0, 10.0, Q + 2.9), 24), 'east': ((26.0, 1.5, Q + 1.8), (4.0, 13.0, Q + 2.2), 24),
         'door': ((-10.0, 1.4, Q + 1.7), (-13.6, 10.0, Q + 2.4), 24), 'front_quay': ((-15.0, -7.0, 1.2), (-19.0, 0.0, 1.2), 26), 'above': ((30.0, -20.0, 36.0), (0.0, 10.0, 0.0), 30), 'land': ((-34.0, 44.0, 15.0), (0.0, 8.0, 3.0), 30)}

def main():
    se = 'se' in sys.argv; os.makedirs(OUT, exist_ok=True); reset(); farger(); solids, glass = build(True); print('%s: %d trekanter' % (LOOK, sum(len(p.vertices) - 2 for o in solids for p in o.data.polygons)), flush=True)
    boat, gl = join(solids, 'BOAT0'), join(glass, 'GLASS0'); house, b1, b2, hk = krandeler(); body, forks = truckdeler(); dr = port(K.C['door']); ch = sjakt(); cx, cy = K.CRANE; tx, ty = K.TRUCK_AT; sx, sy = K.SILO
    if 'tell' in sys.argv and 'se' not in sys.argv: return
    if 'fast' not in sys.argv:
        bm = bmesh.new(); s_ = 160; bm.faces.new([bm.verts.new(p) for p in ((-s_, -s_, 0), (s_, -s_, 0), (s_, s_, 0), (-s_, s_, 0))]); w = obj_from_bm('water', bm, [mat('water', (0.03, 0.09, 0.12), 0.9)])
        ys = [DEPTH - 9, DEPTH + 0.35, 60, 160]; zs = [-4.0, Q - 0.03, 7.0, 15.0]; shore = grid('shore', [[(x, y, z) for y, z in zip(ys, zs)] for x in (-160, 160)], lambda i, j: mat('land', (0.27, 0.31, 0.22), 0.05), out=lambda c: (0, 0, 1))
        sr = bpyutil.setup_render; bpyutil.setup_render = lambda w_, h_, samples=32, **kw: sr(w_, h_, int(os.environ.get('SAMPLES', '16')), **kw)
        n = [a for a in sys.argv[1:] if a in SHOTS] or [a for a in SHOTS if a[:4] != 'lang']; any(a[:4] == 'lang' for a in n) and print('vinge: %d trekanter' % sum(len(p.vertices) - 2 for p in vingeobj(True).data.polygons), flush=True); beauty(OUT, 'mo_' + LOOK, 0.0, [(k, *SHOTS[k]) for k in n]); bpy.data.objects.remove(shore, do_unlink=True)
        if se: return
    R = K.rel_game; more = [{'name': n_, 'obj': o, 'xf_p': R(p), 'ao': ao, 'show': True} for n_, o, p, ao in (('crane_house', house, (cx, cy, Q + 1.1), True), ('crane_boom1', b1, (cx, cy, K.CR_PIV), True), ('crane_boom2', b2, (cx, cy, K.CR_PIV), True), ('crane_hook', hk, (cx, cy, 0.0), False), ('truck', body, (tx, ty, Q), True), ('truck_forks', forks, (tx, ty, Q), False), ('door', dr, (DX, DY, Q + DH), False), ('chute', ch, (sx, sy, K.CHUTE_Z), True))]
    more += [{'name': 'vinge', 'obj': lambda: vingeobj(True), 'ao': True}, {'name': 'lvinge', 'obj': lambda: vingeobj(False), 'ao': False}]
    ex = {'frame': 'kystfiske harbour unit: x along the quay face, y up from mean sea level, z out to sea; metres', 'name': L['name'], 'look': LOOK, 'anchors': anchors()}
    export_boat(build, K.to_game, K.to_game_n, OUT, FILE + '.glb', os.path.join(ROOT, 'src', 'data', FILE + '.b64'), ex, side=None, dry='dry' in sys.argv, more=more)
    if 'dry' not in sys.argv: fjern(ROOT)


if __name__ == '__main__':
    main()
