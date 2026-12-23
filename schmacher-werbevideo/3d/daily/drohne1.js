// Drohnenflug in einer Einstellung: um den Park, durchs Tor in Halle 4, umdrehen, hinaus, Park von oben
export const DURATION = 42;
const LK = { elev: 42.3, azim: 113.6, turbidity: 3.2, rayleigh: 1.3, mie: 0.004, sunI: 6.5, sunColor: 0xffe6c4, hemiI: 0.9, exposure: 0.62, fog: 0xcfd6de, fogD: 0.00022, envI: 2.3, intI: 1.0, bloom: 0.14 };
export const SHOTS = c => {
  const X = c.heroX0 + 4.3;
  // [t, Position, Blickziel]
  const K = [[0, [104, 34, -72], [26, 2, -6]], [4, [62, 17, -46], [28, 3, -10]], [7.5, [26, 8, -36], [22, 3.4, -14]], [10.5, [-7, 7.5, -31], [12, 3.4, -13]], [13, [-22, 9, -8], [8, 3, -3]], [15.5, [-9, 8, 14], [16, 3, 0]],
    [18, [12, 4.6, 16], [23, 2.6, 0]], [20, [X - .6, 2.6, 10], [X, 2.6, -6]], [21.8, [X, 2.4, 1.2], [X - .1, 2.9, -9]], [23.8, [X + .9, 2.3, -5.2], [X - .8, 3.0, -14]], [25.3, [X + 1.3, 2.3, -6.4], [X - 6, 2.5, -7.4]], [26.8, [X + .7, 2.3, -5.4], [X, 2.4, 6]],
    [28.6, [X, 2.45, 1.4], [X + .4, 2.8, 14]], [30.2, [X + 1.5, 6, 11], [X + 9, 5.5, 21]], [31.8, [34, 17, 27], [48, 6, 14]], [33.6, [37, 36, 37], [27, 0, 1]], [36.2, [30, 48, 27], [24.5, 0, -1]], [42, [25, 60, 13], [24.3, 0, 1]]];
  let py = null; const P = K.map(([t, p, g]) => { const d = g.map((v, i) => v - p[i]); let y = Math.atan2(d[0], -d[2]); if (py !== null) { while (y - py > Math.PI) y -= 2 * Math.PI; while (y - py < -Math.PI) y += 2 * Math.PI; } py = y; return [t, ...p, y, Math.atan2(d[1], Math.hypot(d[0], d[2]))]; });
  const N = P.length, sl = P.map((p, i) => p.map((v, j) => { const a = P[Math.max(0, i - 1)], b = P[Math.min(N - 1, i + 1)]; return (b[j] - a[j]) / (b[0] - a[0]); }));
  const raw = t => { t = Math.min(DURATION, Math.max(0, t)); let i = 0; while (i < N - 2 && t > P[i + 1][0]) i++; const h = P[i + 1][0] - P[i][0], k = (t - P[i][0]) / h, k2 = k * k, k3 = k2 * k;
    return [1, 2, 3, 4, 5].map(j => (2 * k3 - 3 * k2 + 1) * P[i][j] + (k3 - 2 * k2 + k) * h * sl[i][j] + (3 * k2 - 2 * k3) * P[i + 1][j] + (k3 - k2) * h * sl[i + 1][j]); };
  const at = t => { const o = [0, 0, 0, 0, 0]; let w = 0; for (let q = -10; q <= 10; q++) { const g = Math.exp(-q * q / 32), r = raw(t + q * 0.05); w += g; r.forEach((v, j) => o[j] += v * g); } return o.map(v => v / w); }; // geglättet wie ein Gimbal
  window.DROHNE = at;
  const inn = t => { const s = (a, b) => { const k = Math.min(1, Math.max(0, (t - a) / (b - a))); return k * k * (3 - 2 * k); }; return s(20.6, 22.6) * (1 - s(27, 28.8)); };
  return [{ dur: DURATION, lookFn: k => ({ ...LK, exposure: +(LK.exposure + .10 * inn(k * DURATION)).toFixed(3) }),
    posFn: t => { const a = at(t); return [a[0], a[1] + .02 * Math.sin(t * 2.1), a[2]]; },
    tgtFn: t => { const a = at(t); const y = a[3] + .003 * Math.sin(t * 1.7), p = a[4]; return [a[0] + 10 * Math.sin(y) * Math.cos(p), a[1] + 10 * Math.sin(p), a[2] - 10 * Math.cos(y) * Math.cos(p)]; },
    fov: 50, pfov: 0.72, door: [14.5, 18.2], shadowC: [26, 0, 2], shadowR: 46, ao: 0.9, leer: 1, intFn: t => t < 35 }];
};
