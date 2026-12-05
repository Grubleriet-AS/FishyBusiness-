"""The quiz chalkboard in src/data/pub.b64 read ZIUQ (players, 02.12.2026): pub.py laid the word out along -y on the board on the left
wall, which is the viewer's left there. pub.py is right now (the right vector +y, the chalk lines from the left edge), but a new bake
also takes in the figures from arbeider.py as they are today, which have changed since the pub was baked (the bartender's head came out
broken, and 23 000 more triangles). Until Puben 2 P1 bakes the room without the people (docs/planer/puben-2.md), this mirrors only the
chalk on the board in the GLB as it is: the vertices of the word and the lines, about the board's middle, nothing else touched.

    python3 tools/harbour/pub_tavle.py          -> src/data/pub.b64 with the board mirrored (once: it checks the word is still mirrored)
    python3 tools/harbour/pub_tavle.py check    -> says which way the word reads, writes nothing

Frame: pub.py's x, y, z (y into the room, z up) is the game's x, z, -y. The board: CHALK in pub.py, x = -5.97, y 6.15-7.25, z 1.1-1.85;
the chalk lies 22-23 mm in front of it (x -5.948 and -5.947), the board's face 20 mm (x -5.95), so 1 mm in x tells them apart (the
positions are 16-bit over 30 m: 0.92 mm a step)."""
import base64, json, os, struct, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B64 = os.path.join(ROOT, 'src', 'data', 'pub.b64')
CX, Y0, Y1, Z0, Z1 = -5.97, 6.15, 7.25, 1.1, 1.85     # CHALK in pub.py
ZC = -(Y0 + Y1) / 2                                   # the board's middle along the game's z


def load():
    u = bytearray(base64.b64decode(open(B64).read().strip()))
    jl = struct.unpack_from('<I', u, 12)[0]
    J = json.loads(u[20:20 + jl]); bo = 20 + jl + 8
    return u, J, bo


def chalk(u, J, bo):
    """the room's position accessor and the indices of the chalk's vertices, with their game positions"""
    nd = next(n for n in J['nodes'] if n['name'] == 'room')
    pr = J['meshes'][nd['mesh']]['primitives'][0]; a = J['accessors'][pr['attributes']['POSITION']]; bv = J['bufferViews'][a['bufferView']]
    assert a['componentType'] == 5122 and a['normalized'] and a['type'] == 'VEC3'
    off, st, t, s = bo + bv.get('byteOffset', 0) + a.get('byteOffset', 0), bv.get('byteStride', 6), nd['translation'], nd['scale']
    out = []
    for i in range(a['count']):
        q = struct.unpack_from('<3h', u, off + i * st); p = [t[k] + s[k] * max(q[k] / 32767, -1.0) for k in range(3)]
        # in front of the board by 21.5-24 mm, inside its frame
        if CX + 0.0215 < p[0] < CX + 0.024 and Y0 < -p[2] < Y1 and Z0 < p[1] < Z1: out.append((i, p))
    return off, st, t, s, out


def word_side(pts):
    """the word sits in the top band of the board; its glyphs are wider on the side where Q is: Q's tail, measured as where the word's
    lowest point is. Q is the first letter, so in a word that reads right it is on the viewer's left (the game's +z side of the middle
    here: the viewer looks along -x, so left is -y in pub.py, +z in the game)"""
    w = [p for _, p in pts if p[1] > Z1 - 0.26]
    lo = min(w, key=lambda p: p[1])
    return 'riktig' if lo[2] > ZC else 'speilvendt'


def main():
    u, J, bo = load(); off, st, t, s, pts = chalk(u, J, bo)
    side = word_side(pts)
    print('kritt: %d hjørner; ordet står %s' % (len(pts), side))
    if 'check' in sys.argv or side == 'riktig': return
    for i, p in pts:
        z = 2 * ZC - p[2]; n = round((z - t[2]) / s[2] * 32767)
        struct.pack_into('<h', u, off + i * st + 4, max(-32767, min(32767, n)))
    open(B64, 'w').write(base64.b64encode(bytes(u)).decode())
    u, J, bo = load(); print('etter: ordet står', word_side(chalk(u, J, bo)[4]))


if __name__ == '__main__':
    main()
