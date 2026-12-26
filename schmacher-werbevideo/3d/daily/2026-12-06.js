// „Es ist ein Match!“ – Dating-App-Format: Profilfotos der Halle (Standbilder, je 1 s Einstellung, Mitte wird als Still gerendert)
// 1 Halle weit (Galerie-Blick) · 2 Büro mit Fensterband · 3 Fußbodenheizung (Röntgen) · 4 Luftbild mit Karawanken · 5 Tor offen von innen
import { look } from './2026-11-24.js';
const SUNB = { elev: 30, azim: 25, turbidity: 2.6, rayleigh: 1.0, mie: 0.004, sunI: 3.2, sunColor: 0xfff2e2, hemiI: 0.55, exposure: 0.5, fog: 0xc6d4e4, fogD: 0.00018, envI: 1.0 };
const INT = { ...SUNB, exposure: 0.42, hemiI: 0.28, intI: 1.05, fogD: 0.0001 };
export const DURATION = 5;
export const SHOTS = (c) => {
  const X = c.heroX0 + 4.3;
  const S = (o) => ({ dur: 1, ao: 0.9, ease: k => k, shadowR: 14, look: INT, doorOpen: 1, van: [-8.3, -8.3], ...o });
  return [
    S({ pos: [[X - 0.3, 5.2, -9.4], [X - 0.3, 5.2, -9.4]], target: [[X - 0.6, 0.6, 0.5], [X - 0.6, 0.6, 0.5]], fov: 66, shadowC: [X, 0, -6] }),
    S({ pos: [[23.6, 4.35, -10.3], [23.6, 4.35, -10.3]], target: [[24.4, 4.1, -15], [24.4, 4.1, -15]], fov: 60, shadowC: [X, 0, -12], shadowR: 12 }),
    S({ floorx: [0.6, 0.6], van: [30, 30], pos: [[X - 1.2, 1.0, -1.0], [X - 1.2, 1.0, -1.0]], target: [[X + 0.2, 0, -8], [X + 0.2, 0, -8]], fov: 58, shadowC: [X, 0, -6] }),
    S({ look: look(0.42), pos: [[X + 18, 24, -48], [X + 18, 24, -48]], target: [[X - 4, 1, -10], [X - 4, 1, -10]], fov: 50, shadowC: [24, 0, -10], shadowR: 50 }),
    S({ pos: [[X - 2.6, 1.6, -9.5], [X - 2.6, 1.6, -9.5]], target: [[X + 0.3, 2.0, 2], [X + 0.3, 2.0, 2]], fov: 62, shadowC: [X, 0, -4] }),
  ];
};
