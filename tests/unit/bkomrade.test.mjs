// #611 (tilbakemelding #1198): Greenland halibut on Tromsøflaket. eggaArea cut the fish to 40 % north of 70.3° N as «Vest-Finnmark»,
// but the landing notes' main area 04 starts north of a staircase (Fiskeridirektoratet's hovedomraader_fom_2018, asked point by
// point 13.12.2026; the area each point is in is written after it). 05 is full strength, 04 is × 0.4, 03 (Øst-Finnmark) × 0.6.
// Seen red 13.12.2026 against the working branch before the fix: 70.9° N 15.5° E and 70.4° N 17° E came out 0.4 (both 05),
// 70.1° N 18.5° E came out 1 (04), and 71.2° N 26.2° E 0.4 (03).
export default function (t){
  const K = t.K, P = K.P, eggaArea = K.get('eggaArea');
  const H = (Date.UTC(2028, 5, 15, 12) - K.EPOCH) / 36e5;   // June: no winter shift north or south
  const at = (lat, lon) => eggaArea(P(lat, lon), 600, H, 1);
  const cases = [
    [70.9, 15.5, 1, '05'], [71.1, 15.5, 0.4, '04'],
    [70.4, 17.0, 1, '05'], [70.6, 17.0, 0.4, '04'], [70.5625, 17.15, 0.4, '04 (Tromsøflaket)'],
    [69.95, 18.5, 1, '05'], [70.1, 18.5, 0.4, '04'],
    [71.2, 25.5, 0.4, '04'], [71.2, 26.2, 0.6, '03'],
  ];
  for (const [lat, lon, want, area] of cases) t.near(at(lat, lon), want, 1e-9, `blåkveita på ${lat}° N ${lon}° Ø (område ${area}) har styrke ${want}`);
}
