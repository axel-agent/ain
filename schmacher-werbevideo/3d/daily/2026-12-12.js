// „Der Wunschzettel“ – Advent/Christkind: Standbilder im Schnee (winter=1)
// 1 Anlage schräg von oben (für die Schneekugel) · 2 Halle mit Lager · 3 Büro auf der Galerie · 4 Fußbodenheizung · 5 Front mit offenem, leuchtendem Tor im Schnee
import { look } from './2026-11-24.js';
const SUNB = { elev: 30, azim: 25, turbidity: 2.6, rayleigh: 1.0, mie: 0.004, sunI: 3.2, sunColor: 0xfff2e2, hemiI: 0.55, exposure: 0.5, fog: 0xc6d4e4, fogD: 0.00018, envI: 1.0 };
const INT = { ...SUNB, exposure: 0.42, hemiI: 0.28, intI: 1.05, fogD: 0.0001 };
export const DURATION = 5;
export const SHOTS = (c) => {
  const X = c.heroX0 + 4.3;
  const S = (o) => ({ dur: 1, ao: 0.9, ease: k => k, shadowR: 14, look: INT, doorOpen: 1, van: [30, 30], snow: false, ...o });
  return [
    S({ look: look(0.5), pos: [[X + 8, 28, 34], [X + 8, 28, 34]], target: [[X + 8, 1, -6], [X + 8, 1, -6]], fov: 42, shadowC: [X + 8, 0, -8], shadowR: 60 }),
    S({ pos: [[X - 1.0, 1.7, -3], [X - 1.0, 1.7, -3]], target: [[X + 0.6, 3, -13], [X + 0.6, 3, -13]], fov: 64, shadowC: [X, 0, -7] }),
    S({ pos: [[22.2, 4.5, -11.6], [22.2, 4.5, -11.6]], target: [[25.5, 4.0, -14.5], [25.5, 4.0, -14.5]], fov: 60, shadowC: [X, 0, -12], shadowR: 12 }),
    S({ floorx: [0.3, 0.3], pos: [[X + 0.8, 1.0, -9.5], [X + 0.8, 1.0, -9.5]], target: [[X - 0.3, 0, -4.5], [X - 0.3, 0, -4.5]], fov: 62, shadowC: [X, 0, -7] }),
    S({ look: look(0.5), pos: [[X + 6, 1.4, 10], [X + 6, 1.4, 10]], target: [[X, 2.6, -2], [X, 2.6, -2]], fov: 55, shadowC: [X, 0, 0], shadowR: 25 }),
  ];
};
