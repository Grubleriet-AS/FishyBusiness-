# What boats of the game's sizes live from in Scotland, harbour by harbour: MMO's landings 2021-2025 (UK sea fisheries annual statistics 2025,
# Open Government Licence v3.0; Contains public sector information licensed under the Open Government Licence v3.0), the mean of 2023-2025.
#   python3 tools/verden/skottland.py    writes docs/planer/verden/skottland.md (about a minute; the file is 100 MB, 2.9 GB unpacked)
import collections, os, re, subprocess, felles as F
URL = 'https://assets.publishing.service.gov.uk/media/6ae1c6f839d29f3f9b9b3ef1/SFS25_UK_into_all_ports_non_uk_into_uk_ports_landings_2021_25.ods'
GAME = {'Lobsters', 'Nephrops (Norway Lobster)', 'Crabs (C.P.Mixed Sexes)', 'Mackerel', 'Herring', 'Cod', 'Haddock', 'Saithe', 'Pollack', 'Ling', 'Tusk', 'Monks or Anglers', 'Halibut', 'Halibut - Greenland', 'Redfishes', 'Ballan Wrasse', 'Corkwing wrasse', 'Goldsinny-wrasse', 'Rock cook', 'Cuckoo Wrasse'}
NO = {'Lobsters': 'Hummer', 'Nephrops (Norway Lobster)': 'Sjøkreps', 'Crabs (C.P.Mixed Sexes)': 'Taskekrabbe', 'Mackerel': 'Makrell', 'Cod': 'Torsk', 'Haddock': 'Hyse', 'Saithe': 'Sei', 'Pollack': 'Lyr', 'Ling': 'Lange', 'Monks or Anglers': 'Breiflabb', 'Ballan Wrasse': 'Berggylt',
      'Corkwing wrasse': 'Grønngylt', 'Goldsinny-wrasse': 'Bergnebb', 'Crabs - Velvet (Swim)': 'Svømmekrabbe', 'Scallops': 'Kamskjell', 'Whelks': 'Kongsnegl', 'Razor Clam': 'Knivskjell', 'Squid': 'Blekksprut', 'Whiting': 'Hvitting', 'Surf Clams': 'Trauskjell', 'Hake': 'Lysing', 'Megrim': 'Glassvar', 'Plaice': 'Rødspette', 'Queen Scallops': 'Harpeskjell'}
BAND = ['8.00m and under', '8.01 - 10.00m', '10.01 - 12.00m', '12.01 - 15.00m', '15.01 - 18.00m', '18.01 - 24.00m']
C = re.compile(rb'<table:table-cell([^>]*?)(?:/>|>(.*?)</table:table-cell>)', re.S); T = re.compile(rb'<text:p>(.*?)</text:p>', re.S); V = re.compile(rb'office:value="([^"]*)"'); RP = re.compile(rb'number-columns-repeated="(\d+)"')
def cells(r):
    o = []
    for a, b in C.findall(r):
        m = RP.search(a); v = V.search(a); t = T.search(b) if b else None; o += [(v[1] if v else t[1] if t else b'').decode().replace('&amp;', '&')] * (min(int(m[1]), 30) if m else 1)
        if len(o) >= 20: break
    return o
def rows():
    p = subprocess.Popen(['unzip', '-p', F.fetch(URL, 'mmo-2025.ods'), 'content.xml'], stdout=subprocess.PIPE, bufsize=1 << 22); buf = b''
    while d := p.stdout.read(1 << 24):
        buf += d; R = buf.split(b'</table:table-row>'); buf = R.pop()
        for r in R:
            if b'UK - Scotland' in r:
                c = cells(r)
                if len(c) >= 20 and c[0] in ('2023', '2024', '2025') and c[9] == 'UK - Scotland' and c[2].startswith('UK'): yield int(c[1]), c[8], c[10], c[11], c[13], float(c[17] or 0) / 3, float(c[19] or 0) / 3
def main():
    S, G, P, PS, M, W = (collections.Counter() for _ in range(6))
    for mo, port, ln, gear, sp, t, v in rows():
        S[ln, sp] += v; W[ln, sp] += t; G[ln, gear] += v
        if ln in BAND[:2]: P[port] += v; PS[port, sp] += v; M[sp, mo] += t
    tot = {b: sum(v for (l, _), v in S.items() if l == b) for b in BAND}; n = lambda s: NO.get(s, s); L = []; row = lambda *a: '| ' + ' | '.join(map(str, a)) + ' |'
    small = collections.Counter()
    for (l, s), v in S.items():
        if l in BAND[:2]: small[s] += v
    q = sum(small.values()); A = [row(('**%s**' if s in GAME else '%s') % n(s), *(f'{100 * S[b, s] / tot[b]:.0f}' for b in BAND)) for s in [s for s, _ in sum((collections.Counter({s: v / tot[l] for (l, s), v in S.items() if l == b}) for b in BAND), collections.Counter()).most_common(18)]]
    A.append(row('Arter spillet har, i alt', *(f'**{100 * sum(v for (l, s), v in S.items() if l == b and s in GAME) / tot[b]:.0f}**' for b in BAND))); A.append(row('Millioner pund i året', *(f'{tot[b] / 1e6:.1f}'.replace('.', ',') for b in BAND)))
    gs = [g for g, _ in sum((collections.Counter({g: v / tot[l] for (l, g), v in G.items() if l == b}) for b in BAND), collections.Counter()).most_common(7)]; GN = {'Pots and traps': 'Teiner', 'Handlines': 'Håndline, juksa', 'Demersal trawls': 'Trål', 'Dredge': 'Skrape', 'Other passive gears': 'Andre faste redskaper (blant annet dykking)', 'Drift and fixed nets': 'Garn', 'Longlines': 'Line', 'Demersal seine': 'Snurrevad', 'Other mobile gears': 'Andre slepte redskaper'}
    B = [row(GN.get(g, g), *(f'{100 * G[b, g] / tot[b]:.0f}' for b in BAND)) for g in gs]
    H = [row(p, f'{v / 1000:.0f}', ', '.join(f'{n(s).lower()} {100 * x / v:.0f}' for (r, s), x in PS.most_common() if r == p and x / v >= .1)) for p, v in P.most_common(40)]
    K = [row(n(s), *(f'{100 * M[s, m] / max(1e-9, sum(M[s, k] for k in range(1, 13))):.0f}' for m in range(1, 13))) for s, _ in small.most_common(8)]
    open(os.path.join(F.DOC, 'skottland.md'), 'w').write(f'''# Hva småbåtene i Skottland lever av

Laget av `python3 tools/verden/skottland.py`, 29.12.2026. Rettes ikke for hånd. Planen: `docs/planer/verden.md`.

Kilde: Marine Management Organisation, landingene til «UK sea fisheries annual statistics report 2025», snittet av 2023–2025, britiske båter i skotske havner. Open Government Licence v3.0. Fila har havn, art, måned, redskap, båtlengde og fangstrute, altså det samme som sluttsedlene vi bruker i Norge.

- Båtene på 10 m og under landet for {f'{q / 1e6:.1f}'.replace('.', ',')} millioner pund i året i **{len(P)} havner**.
- **{100 * sum(v for s, v in small.items() if s in GAME) / q:.0f} % av verdien** er arter spillet har i dag.

## Artene, i prosent av verdien for hver båtlengde

Uthevet: arter spillet har.

{row('Art', *(b.replace('.00m and under', ' m og under').replace('.01 - ', '–').replace('.00m', ' m') for b in BAND))}
|---|{'---:|' * 6}
''' + '\n'.join(A) + f'''

## Redskapene, i prosent av verdien

{row('Redskap', *(b.replace('.00m and under', ' m og under').replace('.01 - ', '–').replace('.00m', ' m') for b in BAND))}
|---|{'---:|' * 6}
''' + '\n'.join(B) + '''

## Sesongen for båtene på 10 m og under, i prosent av årets tonn

| Art | Jan | Feb | Mar | Apr | Mai | Jun | Jul | Aug | Sep | Okt | Nov | Des |
|---|''' + '---:|' * 12 + '\n' + '\n'.join(K) + '''

## De 40 største havnene for båter på 10 m og under

| Havn | 1000 pund i året | Artene (prosent, fra 10 %) |
|---|---:|---|
''' + '\n'.join(H) + '\n'); print(len(P), 'ports', sorted({s for _, s in S if s not in GAME and small[s] / q > .003}), 'missing names', GAME - {s for _, s in S})
if __name__ == '__main__': main()
