// „Der Betrieb, der zu eng wurde“ – Stummfilm-Parodie: Standbilder (werden schwarz-weiß gegradet)
// 1 Anfahrt von der Straße, Karawanken · 2 Halle aus Bodenhöhe nach oben (Höhe) · 3 Büro auf der Galerie · 4 Fußbodenheizung von oben · 5 Tor offen frontal, nah
import { look } from './2026-11-24.js';
const SUNB = { elev: 30, azim: 25, turbidity: 2.6, rayleigh: 1.0, mie: 0.004, sunI: 3.2, sunColor: 0xfff2e2, hemiI: 0.55, exposure: 0.5, fog: 0xc6d4e4, fogD: 0.00018, envI: 1.0 };
const INT = { ...SUNB, exposure: 0.42, hemiI: 0.28, intI: 1.05, fogD: 0.0001 };
export const DURATION = 5;
export const SHOTS = (c) => {
  const X = c.heroX0 + 4.3;
  const S = (o) => ({ dur: 1, ao: 0.9, ease: k => k, shadowR: 14, look: INT, doorOpen: 1, van: [30, 30], ...o });
  return [
    S({ look: look(0.5), pos: [[X - 13, 1.6, 17], [X - 13, 1.6, 17]], target: [[X + 3, 3.2, -3], [X + 3, 3.2, -3]], fov: 50, shadowC: [X, 0, 0], shadowR: 50 }),
    S({ pos: [[X - 0.9, 0.5, -1.2], [X - 0.9, 0.5, -1.2]], target: [[X + 0.3, 4.8, -12], [X + 0.3, 4.8, -12]], fov: 70, shadowC: [X, 0, -6] }),
    S({ pos: [[22.0, 4.6, -14.8], [22.0, 4.6, -14.8]], target: [[25.0, 4.0, -11.0], [25.0, 4.0, -11.0]], fov: 62, shadowC: [X, 0, -12], shadowR: 12 }),
    S({ floorx: [0.3, 0.3], pos: [[X, 3.4, -6.5], [X, 3.4, -6.5]], target: [[X + 0.4, 0, -8.2], [X + 0.4, 0, -8.2]], fov: 62, shadowC: [X, 0, -7] }),
    S({ look: look(0.5), pos: [[X, 1.6, 12], [X, 1.6, 12]], target: [[X, 3.0, -4], [X, 3.0, -4]], fov: 44, shadowC: [X, 0, 0], shadowR: 25 }),
  ];
};
