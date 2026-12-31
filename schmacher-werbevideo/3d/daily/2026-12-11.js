// „Auf den Beat“ – Musik-Beat-Schnitt: dynamische Standbilder (Weitwinkel, extreme Perspektiven)
// 1 Tor offen, Froschperspektive · 2 Fassade lange Flucht · 3 von der Galerie aufs Tor · 4 Halle von hinten · 5 Luftbild steil · 6 Fußbodenheizung bodennah
import { look } from './2026-11-24.js';
const SUNB = { elev: 30, azim: 25, turbidity: 2.6, rayleigh: 1.0, mie: 0.004, sunI: 3.2, sunColor: 0xfff2e2, hemiI: 0.55, exposure: 0.5, fog: 0xc6d4e4, fogD: 0.00018, envI: 1.0 };
const INT = { ...SUNB, exposure: 0.42, hemiI: 0.28, intI: 1.05, fogD: 0.0001 };
export const DURATION = 6;
export const SHOTS = (c) => {
  const X = c.heroX0 + 4.3;
  const S = (o) => ({ dur: 1, ao: 0.9, ease: k => k, shadowR: 14, look: INT, doorOpen: 1, van: [30, 30], ...o });
  return [
    S({ look: look(0.5), pos: [[X, 0.3, 5], [X, 0.3, 5]], target: [[X, 3.6, -3], [X, 3.6, -3]], fov: 80, shadowC: [X, 0, 0], shadowR: 25 }),
    S({ look: look(0.5), pos: [[X + 28, 1.2, 9], [X + 28, 1.2, 9]], target: [[X - 6, 2.6, -2], [X - 6, 2.6, -2]], fov: 52, shadowC: [X + 10, 0, 0], shadowR: 50 }),
    S({ pos: [[X - 0.5, 5.2, -12.5], [X - 0.5, 5.2, -12.5]], target: [[X, 0.5, -1], [X, 0.5, -1]], fov: 66, shadowC: [X, 0, -6] }),
    S({ pos: [[X + 1.5, 1.5, -14.2], [X + 1.5, 1.5, -14.2]], target: [[X - 0.6, 1.9, 0], [X - 0.6, 1.9, 0]], fov: 72, shadowC: [X, 0, -7] }),
    S({ look: look(0.5), pos: [[X + 10, 45, 30], [X + 10, 45, 30]], target: [[X + 8, 0, -8], [X + 8, 0, -8]], fov: 45, shadowC: [X + 8, 0, -8], shadowR: 60 }),
    S({ floorx: [0.3, 0.3], pos: [[X, 0.6, -0.8], [X, 0.6, -0.8]], target: [[X, 0.1, -10], [X, 0.1, -10]], fov: 64, shadowC: [X, 0, -6] }),
  ];
};
