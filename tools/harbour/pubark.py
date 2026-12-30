"""The printed things in the pub (steg 329): the bottles' labels, the notes on the board, the framed photographs and the sea chart, drawn here
(Pillow) to tools/harbour/out/pub/ for pubrom.py. No real name of a firm or a brand anywhere; the photographs are sepia crops of Poly
Haven's harbour panoramas (CC0).

    python3 tools/harbour/pubark.py"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); UT = os.path.join(HERE, 'out', 'pub'); PH = os.path.join(HERE, 'out', 'ph')
F = lambda n, s: ImageFont.truetype(next(p for p in ('/usr/share/fonts/truetype/' + q for q in {'s': ('dejavu/DejaVuSerif-Bold.ttf',), 'n': ('dejavu/DejaVuSerif.ttf', 'dejavu/DejaVuSerif-Bold.ttf'), 'g': ('dejavu/DejaVuSans-Bold.ttf',), 'v': ('dejavu/DejaVuSans.ttf',)}[n]) if os.path.exists(p)), s)
R = random.Random(4)


def slitt(im, k=10, gul=(1.0, 0.965, 0.87)):
    """paper that has stood on a shelf: a little yellow, uneven, darker at the edges"""
    a = np.asarray(im.convert('RGB'), np.float32); h, w = a.shape[:2]; r = np.random.default_rng(R.randrange(9999)); n = np.asarray(Image.fromarray(r.integers(0, 255, (12, 12), np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w - 1 - x) / w, np.minimum(y, h - 1 - y) / h); a = a * np.array(gul) * (0.86 + 0.14 * n + np.minimum(0, e - 0.04) * 3)[..., None] + r.normal(0, k * 0.4, (h, w, 1)); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def midt(d, y, t, f, fill, w=256):
    b = d.textbbox((0, 0), t, font=f); d.text(((w - b[2] + b[0]) / 2 - b[0], y), t, font=f, fill=fill)


# ---------- the labels: 4 by 3 of 256 x 256 ----------
ETI = [('AKEVITT', 'Gammel lagret', '#efe4c6', '#23324d', 'skip'), ('ROM', 'Mørk', '#e7d5a4', '#6d1a14', 'anker'), ('WHISKY', '8 år', '#1c1b1a', '#d8b15e', 'ramme'), ('GIN', 'Tørr', '#dfe9e6', '#1d4d4a', 'fjell'),
       ('BITTER', 'Bar og urter', '#33512f', '#efdca4', 'ramme'), ('LIKØR', 'Multe', '#f0dfb0', '#a75a12', 'sol'), ('KONJAKK', 'V. S. O. P.', '#f2ead2', '#4a2b14', 'krone'), ('PORTVIN', 'Rød', '#26161a', '#c9a765', 'krone'),
       ('PUNSJ', 'Arrak', '#d9b13f', '#3a1c10', 'anker'), ('AKEVITT', 'Fiskerens', '#f4efe2', '#8a1d1a', 'fisk'), ('VODKA', '40 %', '#e9eef2', '#26415f', 'fjell'), ('BRENNEVIN', '1 liter', '#f0e9d2', '#2a2a2a', 'skip')]


def etiketter():
    W = Image.new('RGB', (1024, 768))
    for i, (t, u, bg, fg, m) in enumerate(ETI):
        im = Image.new('RGB', (512, 512), bg); d = ImageDraw.Draw(im); d.rectangle((14, 14, 497, 497), outline=fg, width=6); d.rectangle((28, 28, 483, 483), outline=fg, width=2)
        cx, cy = 256, 150
        if m == 'skip': d.polygon([(cx - 70, cy + 30), (cx + 70, cy + 30), (cx + 48, cy + 58), (cx - 52, cy + 58)], fill=fg); d.line((cx, cy - 74, cx, cy + 30), fill=fg, width=5); d.polygon([(cx + 6, cy - 66), (cx + 62, cy + 18), (cx + 6, cy + 18)], fill=fg); d.polygon([(cx - 6, cy - 50), (cx - 48, cy + 18), (cx - 6, cy + 18)], fill=fg)
        if m == 'anker': d.ellipse((cx - 14, cy - 76, cx + 14, cy - 48), outline=fg, width=7); d.line((cx, cy - 48, cx, cy + 58), fill=fg, width=11); d.line((cx - 34, cy - 26, cx + 34, cy - 26), fill=fg, width=9); d.arc((cx - 62, cy - 34, cx + 62, cy + 60), 15, 165, fill=fg, width=11)
        if m == 'fjell': d.polygon([(cx - 100, cy + 50), (cx - 46, cy - 44), (cx - 16, cy + 2), (cx + 26, cy - 70), (cx + 104, cy + 50)], fill=fg)
        if m == 'sol': d.ellipse((cx - 40, cy - 46, cx + 40, cy + 34), fill=fg); [d.line((cx + 50 * math.cos(a), cy - 6 + 50 * math.sin(a), cx + 74 * math.cos(a), cy - 6 + 74 * math.sin(a)), fill=fg, width=6) for a in [k * math.pi / 8 for k in range(16)]]
        if m == 'krone': d.polygon([(cx - 62, cy + 40), (cx - 74, cy - 40), (cx - 32, cy - 2), (cx, cy - 62), (cx + 32, cy - 2), (cx + 74, cy - 40), (cx + 62, cy + 40)], fill=fg)
        if m == 'fisk': d.ellipse((cx - 82, cy - 32, cx + 54, cy + 32), fill=fg); d.polygon([(cx + 40, cy), (cx + 94, cy - 36), (cx + 80, cy), (cx + 94, cy + 36)], fill=fg); d.ellipse((cx - 62, cy - 12, cx - 50, cy), fill=bg)
        if m == 'ramme': d.ellipse((cx - 62, cy - 62, cx + 62, cy + 58), outline=fg, width=6); midt(d, cy - 42, t[0], F('s', 72), fg, 512)
        s = 92
        while d.textbbox((0, 0), t, font=F('s', s))[2] > 410: s -= 4
        midt(d, 240, t, F('s', s), fg, 512); midt(d, 352, u, F('n', 40), fg, 512); d.line((110, 412, 402, 412), fill=fg, width=3); midt(d, 426, 'Norsk tapping', F('v', 24), fg, 512)
        W.paste(slitt(im.resize((256, 256), Image.LANCZOS), 8), (i % 4 * 256, i // 4 * 256))
    W.save(os.path.join(UT, 'etiketter.png'))


# ---------- the notes on the board: 3 by 2 of 300 x 380 ----------
def lapper():
    W = Image.new('RGB', (1200, 760), '#fff'); L = [('#f6f2e6', 'KVEITEFESTIVAL', ['Lørdag på kaia', 'Suppe fra kl. 13', 'Største kveite', 'vinner en støvel'], 'g'), ('#f3e39c', 'TIL SALGS', ['Garnspill, lite brukt', '12 blåser', 'Spør i baren'], 'n'), ('#dfe9ee', 'DUGNAD', ['Vi maler naustet', 'tirsdag kl. 18', 'Ta med kost'], 'g'), ('#f4f1ea', 'TIDEVANN', None, 'v'),
        ('#f3d9d2', 'MISTET', ['Gul lue på', 'Kai 2. Den er', 'fra mormor'], 'n'), ('#f8f5ec', 'KORTKVELD', ['Hver torsdag', 'Alle kan være med', 'Ingen juksing'], 'g'), ('#e9e3cf', 'FISKESUPPE', ['med brød', 'og smør', 'hver fredag'], 'n'), ('#f6f2e6', 'KORET ØVER', ['mandag kl. 19', 'Vi mangler bass'], 'g')]
    for i, (bg, t, li, f) in enumerate(L):
        im = Image.new('RGB', (300, 380), bg); d = ImageDraw.Draw(im); s = 44
        while d.textbbox((0, 0), t, font=F('g', s))[2] > 262: s -= 2
        midt(d, 30, t, F('g', s), '#8a1c16' if i % 3 == 0 else '#1e2c3e', 300); d.line((26, 92, 274, 92), fill='#444', width=2)
        if li:
            for k, q in enumerate(li): midt(d, 124 + k * 46, q, F('n' if f == 'n' else 'v', 26), '#26221e', 300)
        else:
            for k in range(10): d.text((34, 106 + k * 25), '%02d   %02d:%02d   %02d:%02d' % (k + 11, (k * 50 // 60 + 1) % 24, k * 50 % 60, (k * 50 // 60 + 7) % 24, (k * 50 + 12) % 60), font=F('v', 19), fill='#333')
        W.paste(slitt(im, 6, (1.0, 0.985, 0.94)), (i % 4 * 300, i // 4 * 380))
    W.save(os.path.join(UT, 'lapper.png'))


# ---------- the framed photographs (sepia) and the chart ----------
def utsnitt(p, az, el, fov, w, h):
    """a straight picture out of a panorama (equirect .hdr as numpy linear)"""
    a = p; H, W_ = a.shape[:2]; f = 0.5 * w / math.tan(math.radians(fov) / 2); y, x = np.mgrid[0:h, 0:w].astype(np.float32); X = (x - w / 2) / f; Y = -(y - h / 2) / f; Z = np.ones_like(X); e = math.radians(el); Y, Z = Y * math.cos(e) + Z * math.sin(e), Z * math.cos(e) - Y * math.sin(e)
    lon = np.arctan2(X, Z) + math.radians(az); lat = np.arctan2(Y, np.hypot(X, Z)); u = ((lon / (2 * math.pi) + 0.5) % 1) * (W_ - 1); v = (0.5 - lat / math.pi) * (H - 1); return a[v.astype(int), u.astype(int)]


def hdr(p):
    """Radiance RGBE, the new run-length form"""
    b = open(p, 'rb').read(); i = b.index(b'\n\n') + 2; j = b.index(b'\n', i); q = b[i:j].split(); h, w = int(q[1]), int(q[3]); d = np.frombuffer(b, np.uint8, offset=j + 1); o = np.zeros((h, 4, w), np.uint8); k = 0
    for y in range(h):
        k += 4
        for c in range(4):
            x = 0
            while x < w:
                n = int(d[k]); k += 1
                if n > 128: o[y, c, x:x + n - 128] = d[k]; k += 1; x += n - 128
                else: o[y, c, x:x + n] = d[k:k + n]; k += n; x += n
    e = o[:, 3].astype(np.int32); return o[:, :3].transpose(0, 2, 1).astype(np.float32) * np.exp2(e - 136.0)[..., None]


FOTO = [('small_harbour_sunset', -115, 3, 60), ('cape_recife_lighthouse', -10, 5, 42), ('bell_park_pier', -88, -2, 74), ('small_harbour_sunset', 75, 3, 58), ('coastal_rocks', 5, 0, 66), ('small_harbour_sunset', -20, 3, 55)]


def foto():
    sys.path.insert(0, HERE); import json, urllib.request
    get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'texture-fetch/1.0'}), timeout=90).read()
    P = {}; W = Image.new('RGB', (1536, 768))
    for i, (h, az, el, fov) in enumerate(FOTO):
        p = os.path.join(PH, 'h', h + '_2k.hdr')
        if not os.path.exists(p): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(get(json.loads(get('https://api.polyhaven.com/files/' + h))['hdri']['2k']['hdr']['url']))
        if h not in P: P[h] = hdr(p)
        a = utsnitt(P[h], az, el, fov, 512, 384); g = a @ np.array([0.45, 0.45, 0.10]); g = g / np.percentile(g, 90); g = np.clip(g / (1 + g * 0.35), 0, 1) ** (1 / 2.0); g = np.clip((g - 0.06) * 1.08, 0, 1); y, x = np.mgrid[0:384, 0:512]; v = 1 - 0.28 * ((x / 256 - 1) ** 2 + (y / 192 - 1) ** 2) / 2
        s = (g * v)[..., None] * np.array([232, 206, 168]) + (1 - g)[..., None] * np.array([34, 25, 18]); im = Image.fromarray(np.clip(s + np.random.default_rng(i).normal(0, 7, (384, 512, 1)), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)); W.paste(ImageOps.expand(im.resize((472, 344)), 20, '#e4d6b8'), (i % 3 * 512, i // 3 * 384))
    W.save(os.path.join(UT, 'foto.png'))


def draft():
    """a sea chart of a coast that is nowhere: land, depth lines, soundings, a compass rose"""
    r = np.random.default_rng(7); h, w = 600, 840; f = np.zeros((h, w), np.float32)
    for k, a in ((5, 1.0), (10, 0.5), (22, 0.25), (46, 0.12)): f += np.asarray(Image.fromarray(r.random((k, k + 2)).astype(np.float32)).resize((w, h), Image.BICUBIC)) * a
    y, x = np.mgrid[0:h, 0:w]; f = f / f.max() + (x / w - 0.55) * 0.75; im = np.zeros((h, w, 3), np.float32) + np.array([244, 238, 218]); land = f > 0.78; im[f < 0.78] = (226, 233, 226); im[f < 0.6] = (240, 240, 228); im[land] = (224, 203, 150)
    for t in (0.35, 0.5, 0.6, 0.70, 0.78): e = (np.abs(np.gradient((f > t).astype(np.float32))[0]) + np.abs(np.gradient((f > t).astype(np.float32))[1])) > 0; im[e] = (60, 70, 84) if t == 0.78 else (120, 140, 160)
    I = Image.fromarray(im.astype(np.uint8)); d = ImageDraw.Draw(I); q = random.Random(3)
    for k in range(260):
        a, b = q.randrange(14, w - 30), q.randrange(14, h - 24)
        if f[b, a] < 0.75: d.text((a, b), str(max(2, int((0.8 - f[b, a]) * 260 + q.uniform(-6, 6)))), font=F('v', 10), fill='#55606c')
    cx, cy = 170, 440
    for rad, wd in ((86, 2), (74, 1), (30, 1)): d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline='#8a2f5a', width=wd)
    for k in range(72): a = k * math.pi / 36; L = 10 if k % 9 == 0 else 5; d.line((cx + 84 * math.cos(a), cy + 84 * math.sin(a), cx + (84 - L) * math.cos(a), cy + (84 - L) * math.sin(a)), fill='#8a2f5a')
    for k in range(8): a = k * math.pi / 4; L = 70 if k % 2 == 0 else 40; d.polygon([(cx + L * math.sin(a), cy - L * math.cos(a)), (cx + 8 * math.cos(a), cy + 8 * math.sin(a)), (cx - 8 * math.cos(a), cy - 8 * math.sin(a))], outline='#5d2140', fill='#caa6b4' if k % 2 else '#7a2b4e')
    d.rectangle((8, 8, w - 9, h - 9), outline='#333', width=3); d.rectangle((16, 16, w - 17, h - 17), outline='#333', width=1); d.text((46, 40), 'KYSTEN', font=F('s', 40), fill='#2a2a2a'); d.text((48, 92), 'Dybder i meter', font=F('n', 18), fill='#2a2a2a'); slitt(I, 6, (0.98, 0.94, 0.82)).save(os.path.join(UT, 'draft.png'))


if __name__ == '__main__':
    os.makedirs(UT, exist_ok=True); etiketter(); lapper(); draft(); foto(); print(sorted(os.listdir(UT)))
