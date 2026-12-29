"""The rooms' renders to the game's pictures (Pillow; after naustrom.py alt or pubrom.py alt): the front faces the bench and the wall share are
put together from two renders, everything is sharpened a touch for the screen and saved as WebP to src/data/rom/.

    python3 tools/harbour/romlagre.py naust"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); UT = os.path.join(HERE, 'out', 'rom'); DATA = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'src', 'data', 'rom')
Q = 80


def ut(a, navn, q=Q):
    i = a if isinstance(a, Image.Image) else Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8)); i = i.convert('RGB').filter(ImageFilter.UnsharpMask(1.1, 55, 1)); p = os.path.join(DATA, navn + '.webp'); i.save(p, quality=q, method=6); return os.path.getsize(p)


def ild(rom):
    p = os.path.join(UT, 'ild.npy' if rom == 'naust' else rom + '-ild.npy')
    if os.path.exists(p): a = np.load(p); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert('RGB').save(os.path.join(DATA, rom + '-ild.webp'), quality=90, method=6)


def naust():
    n = 0; les = lambda k: np.asarray(Image.open(os.path.join(UT, k + '.png')).convert('RGB'), np.float32); har = lambda k: os.path.exists(os.path.join(UT, k + '.png'))
    for t in 'abc':
        if har('naust-f-%s11' % t) and har('naust-f-%s00' % t):
            A, B = les('naust-f-%s11' % t), les('naust-f-%s00' % t); w = A.shape[1]; x = np.clip((np.arange(w) / w - 0.168) / 0.055, 0, 1); m = (x * x * (3 - 2 * x))[None, :, None]   # (0 left of the corner, 1 from the trophy wall on)
            for b, v, a in ((1, 1, A), (0, 0, B), (1, 0, A * (1 - m) + B * m), (0, 1, B * (1 - m) + A * m)): n += ut(a, 'naust-f-%s%d%d' % (t, b, v))
        for k in ('l-%s0', 'l-%s1', 'r-%s', 'u-%s', 'b-%s', 'd-%s'):
            k = 'naust-' + k % t
            if har(k): n += ut(les(k), k, Q if k[6] in 'lr' else 74)
    ild('naust'); print('%.2f MB' % (n / 1e6))


if __name__ == '__main__':
    os.makedirs(DATA, exist_ok=True); globals()[sys.argv[1]]()
