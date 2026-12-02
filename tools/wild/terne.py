"""The common and arctic tern (makrellterne, Sterna hirundo; rødnebbterne, S. paradisaea), one model for both (steg 182). An adult in
summer: about 0.35 m with the streamers and 0.80 m across the long narrow wings (Wikipedia, Wildlife Trusts), white below, pale grey
above with darker outer primaries, a black cap from the bill to the nape, a red bill (the common tern's with a black tip, left out),
a deeply forked white tail with long streamers. Built from the gannet's script with the shapes and the colours changed.

Was: the gannet's docstring follows.
The northern gannet (havsule, Morus bassanus) for the seabird feeding flocks (steg 182; Jonas 01.12.2026: «fugler må vises på en
realistisk måte i 3d visningen med gode animasjoner og oppførsel som virker ekte basert på den virkelige verden»), built in Blender
after the gull (tools/wild/maake.py). An adult: about 0.94 m from the bill's tip to the tail's and 1.75 m across the long, narrow,
pointed wings; white, with the whole hand (the primaries and their coverts) black, the head and the nape washed yellow-buff, a long
pale blue-grey dagger of a bill with black bare skin round the eye and along the gape, a pale eye, a pointed wedge of a tail, and the
dark legs tucked under it (the sources: docs/planer/radar.md, «Kildene for fuglene»). The juveniles (dark brown) are left out.

Parts, each with its own origin so the game can beat and fold the wings (drawWild in view3d/19-wildlife-npc.js):
    body    the bird without its wings, from its middle
    armR    the inner wing, from the shoulder; armL the same mirrored
    handR   the outer wing (the black hand), from the wrist; handL the same mirrored

    python3.11 tools/wild/terne.py          -> src/data/terne.b64, renders in tools/wild/out/
    python3.11 tools/wild/terne.py fast     -> without the renders

Frames as the gull: the game's x to the right, y up, z backwards (faces -z); Blender's x right, y forward, z up."""
import os, sys, math, base64
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'boats')); sys.path.insert(0, HERE)
import bpy, bmesh
from bpyutil import *
import maake
from maake import to_game, to_game_n, rel, mirror_x

OUT = os.path.join(HERE, 'out')
SHO = (0.022, 0.018, 0.012)      # the right shoulder (Blender frame)
WRI = (0.150, 0.012, 0.018)      # the right wrist
TIP = 0.400                      # the wing tip's x (span 0.80 m)

C = maake.C
def colours():
    C['white'] = mat('white', (0.94, 0.94, 0.93), 0.25)
    C['mantle'] = mat('mantle', (0.78, 0.81, 0.84), 0.25)               # the pale grey of the back and the upper wing
    C['buff'] = mat('cap', (0.04, 0.04, 0.05), 0.4)                      # the black cap
    C['black'] = mat('black', (0.40, 0.42, 0.45), 0.3)                  # the outer primaries, darker grey
    C['under'] = mat('under', (0.90, 0.90, 0.89), 0.2)
    C['dusk'] = mat('dusk', (0.70, 0.72, 0.74), 0.25)                   # the tips from below, a darker edge
    C['bill'] = mat('bill', (0.85, 0.14, 0.10), 0.45)
    C['skin'] = mat('skin', (0.04, 0.04, 0.05), 0.5)                     # the bare black skin at the eye and the gape
    C['eye'] = mat('eye', (0.82, 0.88, 0.93), 0.7)
    C['pupil'] = mat('pupil', (0.03, 0.03, 0.03), 0.8)
    C['leg'] = mat('leg', (0.82, 0.16, 0.12), 0.4)

# ---------- the body: a long cigar from the rump to the head's base, the neck thick, the head long ----------
STA = [(-0.090, 0.008, 0.007, 0.000), (-0.070, 0.016, 0.015, 0.000), (-0.045, 0.024, 0.022, 0.000), (-0.015, 0.029, 0.027, 0.000),
       (0.015, 0.028, 0.026, 0.002), (0.040, 0.022, 0.021, 0.005), (0.060, 0.016, 0.017, 0.009), (0.075, 0.015, 0.016, 0.012),
       (0.092, 0.016, 0.017, 0.014), (0.106, 0.013, 0.014, 0.014), (0.117, 0.007, 0.009, 0.013)]

def body():
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in maake.ring(*st, seg=16)] for st in STA]; n = len(R[0])
    for i in range(len(R) - 1):
        for j in range(n):
            k = (j + 1) % n; f = bm.faces.new([R[i][j], R[i][k], R[i + 1][k], R[i + 1][j]])
            c = f.calc_center_median(); y, z = c.y, c.z; zc = STA[i][3]
            # the buff of the head and the nape: the whole head, down the back of the neck a little further than the throat
            f.material_index = 1 if (y > 0.078 and z > zc + 0.001) else (2 if (-0.06 < y < 0.05 and z > zc + 0.018) else 0)
    bm.faces.new(list(reversed(R[0]))); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    parts = [shade(obj_from_bm('body', bm, [C['white'], C['buff'], C['mantle']]), 50)]
    # the bill: a long straight dagger, pale blue-grey, with a black line along the gape
    bl = []
    for y, a, b, dz in ((0.115, 0.006, 0.007, 0.0), (0.128, 0.0045, 0.0055, -0.001), (0.140, 0.003, 0.004, -0.002), (0.150, 0.0015, 0.002, -0.003), (0.156, 0.0005, 0.0007, -0.004)):
        bl.append([(a * math.cos(2 * math.pi * k / 10), y, 0.013 + dz + b * math.sin(2 * math.pi * k / 10)) for k in range(10)])
    parts.append(loft_rings('bill', bl, C['bill'], angle=60))
    for s in (-1, 1):
        parts.append(sphere('eye', (s * 0.011, 0.104, 0.017), 0.0022, C['pupil'], seg=6, rings=3))
        parts.append(cyl('leg', (s * 0.006, -0.03, -0.014), (s * 0.008, -0.07, -0.012), 0.0025, C['leg'], seg=5))
    # the tail: deeply forked with long streamers, white
    bm = bmesh.new(); top = []; bot = []
    for (x, y) in ((-0.010, -0.080), (-0.030, -0.150), (-0.036, -0.235), (-0.026, -0.150), (0.0, -0.118), (0.026, -0.150), (0.036, -0.235), (0.030, -0.150), (0.010, -0.080)):
        top.append(bm.verts.new((x, y, 0.004 - (y + 0.08) * 0.03))); bot.append(bm.verts.new((x, y, 0.001 - (y + 0.08) * 0.03)))
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))
    for i in range(len(top)):
        j = (i + 1) % len(top); bm.faces.new([top[i], bot[i], bot[j], top[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    parts.append(shade(obj_from_bm('tail', bm, [C['white']]), 30))
    for p in parts: apply_all(p)
    return join(parts, 'body')

MANTLE, WHITE, BLACK, UNDER, DUSK = range(5)
def arm():
    # a long narrow inner wing: chord 0.20 m at the body, 0.16 at the wrist, white above and below
    le = lambda u: SHO[1] + 0.012 + (WRI[1] + 0.010 - SHO[1] - 0.012) * u
    te = lambda u: -0.060 + 0.012 * u
    zc = lambda u: SHO[2] + (WRI[2] - SHO[2]) * u
    th = lambda u: 0.012 - 0.005 * u
    return maake.wing_piece('armR', SHO[0], WRI[0], le, te, zc, th, lambda u, v: WHITE if v > 0.9 else MANTLE, lambda u, v: UNDER, 6, 5)

def hand():
    # the hand: swept back to a long point, all black above and below (the primaries and their coverts)
    le = lambda u: WRI[1] + 0.010 - 0.085 * u ** 1.4
    te = lambda u: -0.048 + 0.004 * u
    def te_(u): return min(te(u), le(u) - 0.004 - 0.050 * (1 - u) ** 1.2)
    zc = lambda u: WRI[2] - 0.010 * u * u
    th = lambda u: 0.007 * (1 - u) + 0.0015
    top = lambda u, v: BLACK if (u > 0.55 and v < 0.35) else MANTLE
    bot = lambda u, v: DUSK if u > 0.8 else UNDER
    return maake.wing_piece('handR', WRI[0], TIP, le, te_, zc, th, top, bot, 10, 5)

def main():
    os.makedirs(OUT, exist_ok=True)
    reset(); colours()
    B = body(); A = arm(); H = hand(); AL = mirror_x(A, 'armL'); HL = mirror_x(H, 'handL')
    SL = (-SHO[0], SHO[1], SHO[2]); WL = (-WRI[0], WRI[1], WRI[2])
    parts = [('body', mesh_arrays(B, to_game, to_game_n, ao=False), 1.0),
             ('armR', mesh_arrays(A, rel(SHO), to_game_n, ao=False), 1.0), ('handR', mesh_arrays(H, rel(WRI), to_game_n, ao=False), 1.0),
             ('armL', mesh_arrays(AL, rel(SL), to_game_n, ao=False), 1.0), ('handL', mesh_arrays(HL, rel(WL), to_game_n, ao=False), 1.0)]
    ex = {'frame': 'kystfiske tern: x right, y up, z back (faces -z); body from its middle, arm from the shoulder, hand from the wrist',
          'shoulder': list(to_game(SHO)), 'wrist': list(to_game(WRI)), 'span': 2 * TIP, 'length': 0.35}
    glb = os.path.join(OUT, 'terne.glb'); n = write_glb(glb, parts, ex)
    open(os.path.join(ROOT, 'src', 'data', 'terne.b64'), 'w').write(base64.b64encode(open(glb, 'rb').read()).decode())
    print('terne GLB %.1f KB, %s' % (n / 1024, ', '.join('%s %d' % (p[0], len(p[1]['idx']) // 3) for p in parts)))
    if 'fast' in sys.argv: return
    setup_render(1200, 800, samples=24)
    bpy.context.scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value = (0.62, 0.72, 0.84, 1)
    for nm, loc, look, lens in (('3q', (0.8, -0.85, 0.55), (0.02, 0.0, 0.01), 50), ('top', (0.0, 0.0, 1.2), (0.0, 0.0, 0.0), 45), ('below', (0.35, 0.5, -0.7), (0.02, 0.0, 0.01), 50),
                                ('head', (0.15, 0.28, 0.07), (0.0, 0.11, 0.013), 60), ('side', (1.0, 0.0, 0.02), (0.0, 0.0, 0.01), 50)):
        camera(loc, look, lens=lens); render(os.path.join(OUT, 'terne_%s.png' % nm))

if __name__ == '__main__':
    main()
