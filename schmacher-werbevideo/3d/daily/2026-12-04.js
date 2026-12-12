// „Ein Flug. Kein Schnitt.“ – Plansequenz/FPV-Drohne bei Sonnenaufgang: hoch über der Torseite, Sturzflug aufs Tor,
// das sich öffnet, durch die Halle, die Stiege hinauf, durchs Büro und durchs Fensterband hinaus, Rückblick auf die Anlage.
// Die Kamera läuft über alle Einstellungen auf EINER Bahn (posFn/tgtFn, globale Zeit) – die Einstellungen wechseln nur Licht/Tor.
import { look } from './2026-11-24.js';
export const DURATION = 36;

// Keyframes [Zeit, Position, Blickziel] – nicht gleichmäßige Catmull-Rom-Interpolation über die Zeit
const X = 20.786 + 4.3; // Mitte Einheit 4 (heroX0 + 4.3)
const WX = 23.96;        // Mitte Fensterband Büro (x), y 4.68, Front z = -15
const KF = [
  [0.0, [X + 5, 25, 31], [X, 1.5, -5]],
  [2.5, [X + 3, 13, 19], [X, 2, -2]],
  [5.0, [X + 1.2, 4.6, 9.5], [X, 2.3, -3]],
  [7.0, [X - 0.1, 2.5, 3.6], [X - 0.4, 2.3, -6]],
  [9.0, [X - 0.6, 2.2, -1.2], [X - 2.0, 2.4, -8]],
  [11.2, [X - 2.1, 2.3, -4.6], [21.6, 3.6, -9]],
  [13.4, [22.5, 3.6, -6.9], [22.9, 4.2, -12]],
  [15.6, [23.0, 4.35, -9.6], [WX - 0.3, 4.5, -15]],
  [17.8, [WX - 0.1, 4.55, -12.6], [WX, 4.65, -18]],
  [19.4, [WX, 4.68, -14.6], [WX, 4.6, -22]],
  [20.6, [WX, 5.0, -17.6], [WX + 1.5, 4.2, -26]],
  [22.6, [WX + 3.5, 6.2, -23.5], [WX + 8, 4.0, -17]],
  [25.4, [WX + 13, 8.0, -28], [27, 3.0, -13]],
  [29.0, [WX + 15, 12, -37], [25, 2.5, -10]],
  [36.0, [WX - 6, 22, -50], [24, 2.0, -8]],
];
const lerp3 = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
function path(t, idx) {
  const n = KF.length; t = Math.min(KF[n - 1][0], Math.max(0, t));
  let i = 0; while (i < n - 2 && t > KF[i + 1][0]) i++;
  const P = j => KF[Math.max(0, Math.min(n - 1, j))][idx], T = j => KF[Math.max(0, Math.min(n - 1, j))][0];
  const t0 = T(i), t1 = T(i + 1), h = t1 - t0, u = (t - t0) / h;
  // Tangenten (nicht gleichmäßige Catmull-Rom, über Zeit)
  const tan = j => { const a = Math.max(0, j - 1), b = Math.min(n - 1, j + 1); return P(b).map((v, c) => (v - P(a)[c]) / (T(b) - T(a))); };
  const m0 = tan(i), m1 = tan(i + 1), p0 = P(i), p1 = P(i + 1);
  const h00 = 2 * u ** 3 - 3 * u ** 2 + 1, h10 = u ** 3 - 2 * u ** 2 + u, h01 = -2 * u ** 3 + 3 * u ** 2, h11 = u ** 3 - u ** 2;
  return p0.map((v, c) => h00 * v + h10 * h * m0[c] + h01 * p1[c] + h11 * h * m1[c]);
}
// Licht: Sonnenaufgang außen, warm-hell innen; weicher Übergang beim Durchfliegen von Tor/Fenster
const lerpC = (a, b, t) => { const ch = (c, s) => (c >> s) & 255; let r = 0; for (const s of [16, 8, 0]) r |= Math.round(ch(a, s) + (ch(b, s) - ch(a, s)) * t) << s; return r; };
const mix = (A, B, t) => { const o = {}; for (const f of new Set([...Object.keys(A), ...Object.keys(B)])) { const a = A[f] ?? B[f], b = B[f] ?? A[f]; o[f] = /Color|Sky|fog$/.test(f) ? lerpC(a, b, t) : a + (b - a) * t; } o.elev = Math.round(o.elev * 4) / 4; o.azim = Math.round(o.azim * 2) / 2; return o; };
const OUT = k => look(0.08 + 0.3 * k);                     // Morgengrauen → Morgensonne
const IN = { ...look(0.3), exposure: 0.33, hemiI: 0.28, intI: 1.1, fogD: 0.0001, bloom: 0.2, night: 0 };
const sm = k => { k = Math.min(1, Math.max(0, k)); return k * k * (3 - 2 * k); };
export const SHOTS = (c) => {
  const S = (t0, dur, o) => ({ dur, ao: 0.9, ease: k => k, posFn: lt => path(t0 + lt, 1), tgtFn: lt => path(t0 + lt, 2), fov: 60, pfov: 0.82, ...o });
  return [
    // 1 Sturzflug aufs Tor (Tor öffnet 3,2–6,6 s)
    S(0, 8.2, { door: [3.2, 6.6], doorOpen: 0, van: [-8.3, -8.3], lookFn: k => mix(OUT(k * 8.2 / 36), IN, sm((k * 8.2 - 6.6) / 1.6)), shadowC: [X, 0, -2], shadowR: 30 }),
    // 2 durch die Halle, Stiege hinauf, durchs Büro
    S(8.2, 11.4, { doorOpen: 1, van: [-8.3, -8.3], lookFn: k => mix(IN, OUT(0.55), sm((k * 11.4 - 9.8) / 1.6)), shadowC: [X, 0, -8], shadowR: 12 }),
    // 3 durchs Fensterband hinaus, Kurve, Rückblick und Aufstieg
    S(19.6, 16.4, { doorOpen: 1, van: [-8.3, -8.3], lookFn: k => OUT(0.55 + 0.45 * k), shadowC: [26, 0, -14], shadowR: 40 }),
  ];
};
