"""Rooms the player stands in with a fixed eye (Father's naust, the pub), rendered like a photograph (steg 321 and 329, docs/planer/bygg-2.md):
the room is modelled in full detail, lit and path traced with Cycles from the one place the eye is, and saved as the six faces of a cube the
game draws round the player. What moves (the people, the fish on the wall, the fire) is drawn on top by the game.

The photographs of surfaces and the props are Poly Haven's (https://polyhaven.com/license, CC0: free for any use, no credit asked; checked
29.12.2026). They are fetched to tools/harbour/out/ph/ (not in git) the first time, by the ids the room's script names."""
import bpy, json, math, os, random, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import mathutils
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools', 'boats')]
PH = os.path.join(HERE, 'out', 'ph'); V = mathutils.Vector
UA = {'User-Agent': 'texture-fetch/1.0'}


def get(u, p=None):
    for k in range(4):
        try: d = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read(); break
        except Exception:
            if k == 3: raise
    if p: os.makedirs(os.path.dirname(p), exist_ok=True); open(p + '.del', 'wb').write(d); os.replace(p + '.del', p)
    return d


def hent_ting(i, res='1k'):
    """a prop: its glTF with the pictures, once"""
    d = os.path.join(PH, 'm', i); f = os.path.join(d, i + '.gltf')
    if os.path.exists(f): return f
    q = json.loads(get('https://api.polyhaven.com/files/' + i))['gltf']; g = q.get(res, q[sorted(q)[0]])['gltf']
    for k, v in g['include'].items(): get(v['url'], os.path.join(d, k))
    get(g['url'], f); return f


def hent_flate(i, res='2k'):
    d = os.path.join(PH, 't'); P = {k: os.path.join(d, '%s_%s_%s.jpg' % (i, k, res)) for k in 'dnr'}
    if all(os.path.exists(p) for p in P.values()): return P
    q = json.loads(get('https://api.polyhaven.com/files/' + i))
    for k, m in (('d', 'Diffuse'), ('n', 'nor_gl'), ('r', 'Rough')): get(q[m][res]['jpg']['url'], P[k])
    return P


def hent(ting=(), flater=()):
    with ThreadPoolExecutor(8) as ex: list(ex.map(hent_ting, ting)); list(ex.map(hent_flate, flater))


# ---------- materials ----------
def nodes(m):
    m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); return t, b


def stoff(m, pid, size, tint=(1, 1, 1), keep=0.5, var=0.3, bump=1.0, rough=1.0, bevel=0.003, gloss=None, metal=0.0, mean=None):
    """a photographed surface on a material: size, how many metres the picture covers; tint, the colour it ends at on average; keep, how
    much of the picture's own colour is left (0: only its light and dark); var, how far apart two pieces are; bevel: the edges' rounding"""
    t, b = nodes(m); P = hent_flate(pid); N = t.nodes; L = t.links
    uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'M'; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / size,) * 3; L.new(uv.outputs[0], mp.inputs[0])
    def im(k, data):
        n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(P[k], check_existing=True); n.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; L.new(mp.outputs[0], n.inputs[0]); return n
    d = im('d', False); mean = mean or snitt(P['d'])
    def mix(kind, f, a, c):
        n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = kind; n.inputs[0].default_value = f; n.clamp_result = False
        for v, s in ((a, n.inputs[6]), (c, n.inputs[7])):
            if hasattr(v, 'links'): L.new(v, s)
            else: s.default_value = tuple(v)[:3] + (1,)
        return n.outputs[2]
    lum = 0.2126 * mean[0] + 0.7152 * mean[1] + 0.0722 * mean[2]
    bw = N.new('ShaderNodeRGBToBW'); L.new(d.outputs[0], bw.inputs[0])
    gray = mix('MULTIPLY', 1.0, bw.outputs[0], [c / lum for c in tint]); own = mix('MULTIPLY', 1.0, d.outputs[0], [c / q for c, q in zip(tint, mean)]); c = mix('MIX', keep, gray, own)
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'stk'; ma = N.new('ShaderNodeMapRange'); ma.inputs[3].default_value = 1 - var; ma.inputs[4].default_value = 1 + var; L.new(at.outputs[2], ma.inputs[0]); c = mix('MULTIPLY', 1.0, c, ma.outputs[0])
    va = N.new('ShaderNodeAttribute'); va.attribute_name = 'slitt'; c = mix('MULTIPLY', 1.0, c, va.outputs[0])
    L.new(c, b.inputs['Base Color'])
    r = im('r', True); mr = N.new('ShaderNodeMath'); mr.operation = 'MULTIPLY'; mr.inputs[1].default_value = rough; mr.use_clamp = True; L.new(r.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], b.inputs['Roughness'])
    nm = N.new('ShaderNodeNormalMap'); nm.uv_map = 'M'; nm.inputs[0].default_value = bump; L.new(im('n', True).outputs[0], nm.inputs[1])
    if bevel: bv = N.new('ShaderNodeBevel'); bv.samples = 3; bv.inputs[0].default_value = bevel; L.new(nm.outputs[0], bv.inputs[1]); L.new(bv.outputs[0], b.inputs['Normal'])
    else: L.new(nm.outputs[0], b.inputs['Normal'])
    b.inputs['Metallic'].default_value = metal
    return m


def snitt(p, C={}):
    """the picture's average colour, linear"""
    if p not in C:
        import numpy as np
        i = bpy.data.images.load(p, check_existing=False); i.scale(64, 64); a = np.array(i.pixels[:]).reshape(-1, 4)[:, :3]; bpy.data.images.remove(i)
        a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4); C[p] = tuple(max(0.01, float(x)) for x in a.mean(0))
    return C[p]


def glatt(m, rgb, rough=0.4, metal=0.0, bevel=0.003, emit=None, power=0.0, trans=0.0, coat=0.0, korn=0.0, kornst=90.0):
    """a plain surface: rope, plastic, brass, glass; korn: how rough the casting is to the touch (kornst: grains a metre)"""
    t, b = nodes(m); [t.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = tuple(rgb) + (1,); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = tuple(emit) + (1,); b.inputs['Emission Strength'].default_value = power
    if trans: b.inputs['Transmission Weight'].default_value = trans
    if coat: b.inputs['Coat Weight'].default_value = coat
    if bevel: n = t.nodes.new('ShaderNodeBevel'); n.samples = 3; n.inputs[0].default_value = bevel; t.links.new(n.outputs[0], b.inputs['Normal'])
    if korn:
        c = t.nodes.new('ShaderNodeNewGeometry'); z = t.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = kornst; z.inputs['Detail'].default_value = 5; u = t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = korn; u.inputs['Distance'].default_value = 0.004
        t.links.new(c.outputs['Position'], z.inputs['Vector']); t.links.new(z.outputs[0], u.inputs['Height']); t.links.new(u.outputs[0], b.inputs['Normal'])
        if bevel: t.links.new(n.outputs[0], u.inputs['Normal'])
        r = t.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value = max(0.05, rough - 0.16); r.inputs[4].default_value = min(1, rough + 0.16); t.links.new(z.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], b.inputs['Roughness'])
    return m


def brett(o, seed=1, slitt=None):
    """lay the pictures on an object: the grain along every piece's longest side, each piece from its own place in the picture and with a
    shade of its own ('stk'); slitt(point, normal, material) -> how light it is there (1 as it is)"""
    me = o.data; me.uv_layers.new(name='M'); me.attributes.new('stk', 'FLOAT', 'CORNER'); me.color_attributes.new('slitt', 'FLOAT_COLOR', 'CORNER')
    uv = me.uv_layers['M']; st = me.attributes['stk']; sl = me.color_attributes['slitt']   # (looked up when all three are there: a new one moves the others)
    n = len(me.vertices); up = list(range(n))
    def root(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    seen = {}
    for v in me.vertices:
        k = tuple(round(c, 4) for c in v.co); up[root(v.index)] = root(seen.setdefault(k, v.index))
    for p in me.polygons:
        for v in p.vertices: up[root(v)] = root(p.vertices[0])
    R = {}; best = {}
    for p in me.polygons:
        r = root(p.vertices[0]); vs = p.vertices
        for i in range(len(vs)):
            e = me.vertices[vs[i]].co - me.vertices[vs[i - 1]].co; q = e.length
            if q > best.get(r, (0,))[0]: best[r] = (q, e / q)
    for p in me.polygons:
        r = root(p.vertices[0]); f = R.get(r)
        if f is None: q = random.Random(r * 7919 + seed); f = R[r] = (q.random() * 9, q.random() * 9, q.random())
        d = best.get(r, (1, V((0, 0, 1))))[1]; u = d - p.normal * d.dot(p.normal)
        if u.length < 0.3: u = p.normal.orthogonal()
        u.normalize(); w = p.normal.cross(u)
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = (co.dot(w) + f[0], co.dot(u) + f[1]); st.data[li].value = f[2]
            k = slitt(co, p.normal, me.materials[p.material_index].name) if slitt else 1.0; k = (k, k, k) if isinstance(k, (int, float)) else k; sl.data[li].color = tuple(k) + (1,)
    return o


# ---------- props ----------
def ting(i, loc, rot=(0, 0, 0), s=1.0, only=None, tint=None, _C={}):
    """a prop at a place: rot in degrees; only: the names of the parts to keep. A second one shares the first one's mesh."""
    if i not in _C:
        f = hent_ting(i); a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new = [o for o in bpy.data.objects if o not in a]; _C[i] = [(o.data, o.matrix_world.copy(), o.name) for o in new if o.type == 'MESH']
        for o in new: bpy.data.objects.remove(o)
    M = mathutils.Matrix.Translation(V(loc)) @ mathutils.Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ mathutils.Matrix.Diagonal((s, s, s, 1)) if isinstance(s, (int, float)) else mathutils.Matrix.Translation(V(loc)) @ mathutils.Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ mathutils.Matrix.Diagonal(tuple(s) + (1,))
    out = []
    for me, m, nm in _C[i]:
        if only and not any(k in nm for k in only): continue
        o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); o.matrix_world = M @ m; out.append(o)
    return out


def maal(i):
    """a prop's parts and box, for placing it"""
    O = ting(i, (0, 0, 0)); bpy.context.view_layer.update(); r = []
    for o in O:
        P = [o.matrix_world @ V(c) for c in o.bound_box]; r.append((o.name, [round(min(p[k] for p in P), 3) for k in range(3)], [round(max(p[k] for p in P), 3) for k in range(3)], len(o.data.polygons)))
    for o in O: bpy.data.objects.remove(o)
    return r


# ---------- the picture ----------
SIDER = {'f': (0, 0), 'r': (-90, 0), 'b': (180, 0), 'l': (90, 0), 'u': (0, 90), 'd': (0, -90)}   # the cube's faces: turned left, tipped up (degrees) from looking along +y


def oppsett(samples=96, exposure=0.0, look='AgX - Base Contrast'):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'
    c.max_bounces = 7; c.diffuse_bounces = 4; c.glossy_bounces = 3; c.transmission_bounces = 5; c.transparent_max_bounces = 12; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 6.0; c.blur_glossy = 0.8
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = look; sc.view_settings.exposure = exposure; sc.render.resolution_percentage = 100; sc.render.use_persistent_data = True
    return sc


def kamera(eye, turn=0, tip=0, fov=90):
    sc = bpy.context.scene; cam = sc.camera
    if cam is None: cam = bpy.data.objects.new('oye', bpy.data.cameras.new('oye')); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = eye; cam.rotation_mode = 'ZXY'; cam.rotation_euler = (math.radians(90 + tip), 0, math.radians(turn)); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.angle = math.radians(fov); cam.data.clip_start = 0.02
    cam.rotation_mode = 'XYZ'; cam.rotation_euler = (mathutils.Matrix.Rotation(math.radians(turn), 3, 'Z') @ mathutils.Matrix.Rotation(math.radians(90 + tip), 3, 'X')).to_euler(); return cam


def bilde(path, w, h, fmt='PNG', q=90):
    sc = bpy.context.scene; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.image_settings.file_format = fmt; sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.quality = q; sc.render.filepath = path; bpy.ops.render.render(write_still=True)


def himmel(i, turn=0.0, strength=1.0, res='2k', sat=1.0, vest=None):
    """a photographed sky all round (Poly Haven's HDRIs, CC0): what is seen through the windows, and the light that falls in through them;
    vest: its turn for all that lies to the left (x < 0), when that window should look out on another part of it"""
    p = os.path.join(PH, 'h', '%s_%s.hdr' % (i, res))
    if not os.path.exists(p): get(json.loads(get('https://api.polyhaven.com/files/' + i))['hdri'][res]['hdr']['url'], p)
    sc = bpy.context.scene; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = next(n for n in t.nodes if n.type == 'BACKGROUND')
    e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(p); m = t.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value = (0, 0, math.radians(turn)); c = t.nodes.new('ShaderNodeTexCoord')
    h = t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat
    t.links.new(c.outputs['Generated'], m.inputs[0])
    if vest is not None:
        x = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(c.outputs['Generated'], x.inputs[0]); k = t.nodes.new('ShaderNodeMath'); k.operation = 'LESS_THAN'; k.inputs[1].default_value = 0.0; t.links.new(x.outputs[0], k.inputs[0])
        a = t.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = math.radians(vest - turn); a.inputs[2].default_value = math.radians(turn); t.links.new(k.outputs[0], a.inputs[0])
        w3 = t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(a.outputs[0], w3.inputs[2]); t.links.new(w3.outputs[0], m.inputs['Rotation'])
    t.links.new(m.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], h.inputs['Color']); t.links.new(h.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength
    return bg


# ---------- shapes ----------
def traad(name, lines, r, m, sides=5):
    """thin threads as one mesh: every line a list of points, all of radius r (nets, ropes, long-lines)"""
    vs, fs = [], []
    for P in lines:
        P = [V(p) for p in P]; n = len(P); b0 = len(vs); up = V((0, 0, 1))
        for i, p in enumerate(P):
            d = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; d = d.normalized() if d.length > 1e-9 else V((0, 0, 1))
            if i == 0: s = d.orthogonal().normalized()
            else: s = s - d * s.dot(d); s = s.normalized() if s.length > 1e-6 else d.orthogonal().normalized()
            w = d.cross(s)
            for k in range(sides): a = 2 * math.pi * k / sides; vs.append(p + (s * math.cos(a) + w * math.sin(a)) * r)
            if i: a0 = b0 + (i - 1) * sides; fs += [(a0 + k, a0 + (k + 1) % sides, a0 + sides + (k + 1) % sides, a0 + sides + k) for k in range(sides)]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def lin(P, step=0.02):
    """a line through points (Catmull-Rom), evenly stepped"""
    P = [V(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; n = max(2, int((c - b).length / step))
        for k in range(n): t = k / n; out.append((b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) * 0.5)
    return out + [P[-1]]


def tauverk(name, lines, r, m, lay=3.2):
    """laid rope: three strands twisted round each other along every line; r is the rope's radius"""
    out = []
    for P in lines:
        P = lin(P, r * 1.3); n = len(P); s = None; L = 0.0; S = [[], [], []]
        for i, p in enumerate(P):
            d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); s = d.orthogonal().normalized() if s is None else (s - d * s.dot(d)).normalized(); w = d.cross(s); L += (p - P[i - 1]).length if i else 0
            for k in range(3): a = L / (r * 2 * lay) * 2 * math.pi + k * 2.0944; S[k].append(p + (s * math.cos(a) + w * math.sin(a)) * r * 0.5)
        out += S
    return traad(name, out, r * 0.56, m, 6)


def kveilpunkt(c, R, turns, r, rr, ax=(0, 0, 1), h=3):
    """the points of a hand-coiled rope lying (or hung) at c"""
    ax = V(ax).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); P = []
    for k in range(int(turns * 14)):
        a = 2 * math.pi * k / 14; t = k / 14; q = R * (1 + 0.05 * math.sin(a * 0.37 + t) + rr.uniform(-0.015, 0.015)) - (t % h) * r * 0.8
        P.append(V(c) + (u * math.cos(a) + w * math.sin(a)) * q + ax * (r + int(t / h) * r * 1.8 + (t % h) * r * 0.25 + rr.uniform(0, r * 0.3)))
    return P


def garnduk(name, f, nu, nv, r, m, knots=None):
    """a net: diamond meshes over the surface f(u, v), u and v from 0 to 1; nu by nv meshes"""
    lines = []
    for s in (1, -1):
        for k in range(-nv, nu + nv + 1):
            P = []
            for j in range(nv + 1):
                i = k + s * j * 1.0
                if 0 <= i <= nu: P.append(f(i / nu, j / nv))
                elif P: break
            if len(P) > 1: lines.append(P)
    return traad(name, lines, r, m, 3)


def dreid(name, prof, m, seg=40, loc=(0, 0, 0), rot=None, smooth=40):
    """a turned thing from its profile [(radius, height)] round the z axis"""
    vs, fs = [], []
    for q, z in prof:
        for k in range(seg): a = 2 * math.pi * k / seg; vs.append((q * math.cos(a), q * math.sin(a), z))
    for i in range(len(prof) - 1): fs += [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for k in range(seg)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(m); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(smooth)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc
    if rot: o.rotation_euler = [math.radians(a) for a in rot]
    return o


def flate(name, f, nu, nv, m, thick=0.0):
    """a surface f(u, v), smooth: cloth, a sail, a boat's side"""
    vs = [tuple(f(i / nu, j / nv)) for i in range(nu + 1) for j in range(nv + 1)]; fs = [(i * (nv + 1) + j, i * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j) for i in range(nu) for j in range(nv)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if thick: s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = thick
    return o


def planke(A, p0, p1, w, t, m, up=(0, 0, 1), rr=random, wob=0.003, seg=0, bow=0.0):
    """a sawn plank from p0 to p1 (the middle of its top face), w wide across, t thick below: edges not quite straight, ends not quite square"""
    p0, p1 = V(p0), V(p1); d = p1 - p0; L = d.length; d = d / L; up = V(up); up = (up - d * up.dot(d)).normalized(); s = d.cross(up); n = seg or max(1, int(L / 0.5)); R = []
    for i in range(n + 1):
        q = i / n; e0, e1 = (rr.uniform(-wob, wob) for _ in range(2)); c = p0 + d * (L * q) + up * (bow * math.sin(math.pi * q) + rr.uniform(-wob, wob) * 0.4); en = 0.004 * (1 if i == n else -1 if i == 0 else 0)
        R.append([c - s * (w / 2 + e0) + d * en * rr.random(), c + s * (w / 2 + e1) + d * en * rr.random(), c + s * (w / 2 + e1) - up * t, c - s * (w / 2 + e0) - up * t])
    W = [[A.v(p) for p in r] for r in R]
    for a, b, i in zip(W, W[1:], range(n)):
        c = (R[i][0] + R[i][2]) / 2
        for k in range(4): A.f([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]], m, (R[i][k] + R[i][(k + 1) % 4]) / 2 - c)
    A.f(W[0], m, -d); A.f(W[-1], m, d)
