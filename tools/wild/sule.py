"""The northern gannet (havsule, Morus bassanus) for the seabird feeding flocks (steg 182; Jonas 01.12.2026: «fugler må vises på en
realistisk måte i 3d visningen med gode animasjoner og oppførsel som virker ekte basert på den virkelige verden»), built in Blender
after the gull (tools/wild/maake.py). An adult: about 0.94 m from the bill's tip to the tail's and 1.75 m across the long, narrow,
pointed wings; white, with the whole hand (the primaries and their coverts) black, the head and the nape washed yellow-buff, a long
pale blue-grey dagger of a bill with black bare skin round the eye and along the gape, a pale eye, a pointed wedge of a tail, and the
dark legs tucked under it (the sources: docs/planer/radar.md, «Kildene for fuglene»). The juveniles (dark brown) are left out.

Parts, each with its own origin so the game can beat and fold the wings (drawWild in view3d/19-wildlife-npc.js):
    body    the bird without its wings, from its middle
    armR    the inner wing, from the shoulder; armL the same mirrored
    handR   the outer wing (the black hand), from the wrist; handL the same mirrored

    python3.11 tools/wild/sule.py          -> src/data/sule.b64, renders in tools/wild/out/
    python3.11 tools/wild/sule.py fast     -> without the renders

Frames as the gull: the game's x to the right, y up, z backwards (faces -z); Blender's x right, y forward, z up."""
import os, sys, math, base64
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'boats')); sys.path.insert(0, HERE)
import bpy, bmesh
from bpyutil import *
import maake
from maake import to_game, to_game_n, rel, mirror_x

OUT = os.path.join(HERE, 'out')
SHO = (0.065, 0.045, 0.030)      # the right shoulder (Blender frame), a little forward of the middle
WRI = (0.400, 0.030, 0.042)      # the right wrist: a long arm, as an albatross-like glider's
TIP = 0.875                      # the wing tip's x (span 1.75 m)

C = maake.C
def colours():
    C['white'] = mat('white', (0.94, 0.94, 0.93), 0.25)
    C['mantle'] = C['white']                                             # (the gull's wing_piece paints the top with 'mantle')
    C['buff'] = mat('buff', (0.93, 0.82, 0.52), 0.35)                    # the head and the nape
    C['black'] = mat('black', (0.05, 0.05, 0.06), 0.35)
    C['under'] = mat('under', (0.90, 0.90, 0.89), 0.2)
    C['dusk'] = mat('dusk', (0.10, 0.10, 0.11), 0.3)                     # the hand seen from below: black too
    C['bill'] = mat('bill', (0.66, 0.71, 0.76), 0.45)
    C['skin'] = mat('skin', (0.04, 0.04, 0.05), 0.5)                     # the bare black skin at the eye and the gape
    C['eye'] = mat('eye', (0.82, 0.88, 0.93), 0.7)
    C['pupil'] = mat('pupil', (0.03, 0.03, 0.03), 0.8)
    C['leg'] = mat('leg', (0.20, 0.22, 0.22), 0.4)

# ---------- the body: a long cigar from the rump to the head's base, the neck thick, the head long ----------
STA = [(-0.320, 0.024, 0.020, 0.000), (-0.260, 0.050, 0.044, 0.000), (-0.180, 0.074, 0.068, 0.000), (-0.080, 0.090, 0.084, 0.000),
       (0.020, 0.088, 0.082, 0.004), (0.110, 0.072, 0.068, 0.012), (0.180, 0.054, 0.054, 0.020), (0.240, 0.046, 0.048, 0.026),
       (0.290, 0.047, 0.050, 0.030), (0.330, 0.040, 0.044, 0.030), (0.362, 0.024, 0.028, 0.027)]

def body():
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in maake.ring(*st, seg=16)] for st in STA]; n = len(R[0])
    for i in range(len(R) - 1):
        for j in range(n):
            k = (j + 1) % n; f = bm.faces.new([R[i][j], R[i][k], R[i + 1][k], R[i + 1][j]])
            c = f.calc_center_median(); y, z = c.y, c.z; zc = STA[i][3]
            # the buff of the head and the nape: the whole head, down the back of the neck a little further than the throat
            f.material_index = 1 if (y > 0.235 or (y > 0.185 and z > zc + 0.01)) else 0
    bm.faces.new(list(reversed(R[0]))); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    parts = [shade(obj_from_bm('body', bm, [C['white'], C['buff']]), 50)]
    # the bill: a long straight dagger, pale blue-grey, with a black line along the gape
    bl = []
    for y, a, b, dz in ((0.358, 0.020, 0.022, 0.0), (0.390, 0.014, 0.017, -0.002), (0.420, 0.010, 0.013, -0.004), (0.445, 0.007, 0.009, -0.006),
                        (0.465, 0.004, 0.005, -0.008), (0.478, 0.0012, 0.0015, -0.010)):
        bl.append([(a * math.cos(2 * math.pi * k / 10), y, 0.027 + dz + b * math.sin(2 * math.pi * k / 10)) for k in range(10)])
    parts.append(loft_rings('bill', bl, C['bill'], angle=60))
    for s in (-1, 1):
        # the gape's black line and the bare skin round the eye
        parts.append(cyl('gape', (s * 0.016, 0.352, 0.022), (s * 0.010, 0.435, 0.020), 0.0022, C['skin'], seg=6))
        parts.append(sphere('mask', (s * 0.030, 0.336, 0.040), 0.010, C['skin'], scale=(0.5, 1.3, 0.8), seg=8, rings=5))
        parts.append(sphere('eye', (s * 0.034, 0.334, 0.043), 0.0055, C['eye'], seg=8, rings=4))
        parts.append(sphere('pupil', (s * 0.037, 0.336, 0.044), 0.0026, C['pupil'], seg=6, rings=3))
        parts.append(cyl('leg', (s * 0.020, -0.14, -0.045), (s * 0.026, -0.26, -0.040), 0.007, C['leg'], seg=6))
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((s * 0.016, -0.26, -0.039), (s * 0.040, -0.26, -0.039), (s * 0.034, -0.32, -0.036), (s * 0.020, -0.32, -0.036))]
        bm.faces.new(vs); parts.append(solidify(obj_from_bm('foot', bm, [C['leg']]), 0.004))
    # the tail: a pointed wedge, white
    bm = bmesh.new(); top = []; bot = []
    for (x, y) in ((-0.030, -0.28), (-0.055, -0.36), (-0.030, -0.43), (0.0, -0.475), (0.030, -0.43), (0.055, -0.36), (0.030, -0.28)):
        top.append(bm.verts.new((x, y, 0.010 - (y + 0.28) * 0.04))); bot.append(bm.verts.new((x, y, 0.0 - (y + 0.28) * 0.04)))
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
    le = lambda u: SHO[1] + 0.04 + (WRI[1] + 0.03 - SHO[1] - 0.04) * u
    te = lambda u: -0.135 + 0.03 * u
    zc = lambda u: SHO[2] + (WRI[2] - SHO[2]) * u
    th = lambda u: 0.032 - 0.014 * u
    return maake.wing_piece('armR', SHO[0], WRI[0], le, te, zc, th, lambda u, v: WHITE, lambda u, v: UNDER, 7, 6)

def hand():
    # the hand: swept back to a long point, all black above and below (the primaries and their coverts)
    le = lambda u: WRI[1] + 0.03 - 0.17 * u ** 1.4
    te = lambda u: -0.105 + 0.01 * u
    def te_(u): return min(te(u), le(u) - 0.010 - 0.15 * (1 - u) ** 1.2)
    zc = lambda u: WRI[2] - 0.025 * u * u
    th = lambda u: 0.016 * (1 - u) + 0.003
    top = lambda u, v: BLACK
    bot = lambda u, v: DUSK
    return maake.wing_piece('handR', WRI[0], TIP, le, te_, zc, th, top, bot, 12, 6)

def main():
    os.makedirs(OUT, exist_ok=True)
    reset(); colours()
    B = body(); A = arm(); H = hand(); AL = mirror_x(A, 'armL'); HL = mirror_x(H, 'handL')
    SL = (-SHO[0], SHO[1], SHO[2]); WL = (-WRI[0], WRI[1], WRI[2])
    parts = [('body', mesh_arrays(B, to_game, to_game_n, ao=False), 1.0),
             ('armR', mesh_arrays(A, rel(SHO), to_game_n, ao=False), 1.0), ('handR', mesh_arrays(H, rel(WRI), to_game_n, ao=False), 1.0),
             ('armL', mesh_arrays(AL, rel(SL), to_game_n, ao=False), 1.0), ('handL', mesh_arrays(HL, rel(WL), to_game_n, ao=False), 1.0)]
    ex = {'frame': 'kystfiske gannet: x right, y up, z back (faces -z); body from its middle, arm from the shoulder, hand from the wrist',
          'shoulder': list(to_game(SHO)), 'wrist': list(to_game(WRI)), 'span': 2 * TIP, 'length': 0.955}
    glb = os.path.join(OUT, 'sule.glb'); n = write_glb(glb, parts, ex)
    open(os.path.join(ROOT, 'src', 'data', 'sule.b64'), 'w').write(base64.b64encode(open(glb, 'rb').read()).decode())
    print('sule GLB %.1f KB, %s' % (n / 1024, ', '.join('%s %d' % (p[0], len(p[1]['idx']) // 3) for p in parts)))
    if 'fast' in sys.argv: return
    setup_render(1200, 800, samples=24)
    bpy.context.scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value = (0.62, 0.72, 0.84, 1)
    for nm, loc, look, lens in (('3q', (1.8, -1.9, 1.2), (0.05, 0.0, 0.02), 50), ('top', (0.0, 0.0, 2.6), (0.0, 0.0, 0.0), 45), ('below', (0.8, 1.1, -1.6), (0.05, 0.0, 0.02), 50),
                                ('head', (0.40, 0.75, 0.18), (0.0, 0.36, 0.03), 60), ('side', (2.2, 0.0, 0.05), (0.0, 0.0, 0.02), 50)):
        camera(loc, look, lens=lens); render(os.path.join(OUT, 'sule_%s.png' % nm))

if __name__ == '__main__':
    main()
