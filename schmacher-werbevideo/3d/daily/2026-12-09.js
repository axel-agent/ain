// „Ziel erreicht“ – Navi-Parodie: Standbilder bei Tag
// 1 Senkrecht von oben (Karte) · 2 Anfahrt aufs offene Tor (Fahrerhöhe) · 3 Halle vom Tor aus · 4 Büro Richtung Halle · 5 schräg von oben (Landeanflug) · 6 Fußbodenheizung (Röntgen) Richtung Tor
import { look } from './2026-11-24.js';
const SUNB = { elev: 34, azim: 25, turbidity: 2.6, rayleigh: 1.0, mie: 0.004, sunI: 3.2, sunColor: 0xfff2e2, hemiI: 0.55, exposure: 0.5, fog: 0xc6d4e4, fogD: 0.00018, envI: 1.0 };
const INT = { ...SUNB, exposure: 0.42, hemiI: 0.28, intI: 1.05, fogD: 0.0001 };
export const DURATION = 6;
export const SHOTS = (c) => {
  const X = c.heroX0 + 4.3;
  const S = (o) => ({ dur: 1, ao: 0.9, ease: k => k, shadowR: 14, look: INT, doorOpen: 1, van: [30, 30], ...o });
  return [
    S({ look: look(0.5), pos: [[X + 8, 95, -6], [X + 8, 95, -6]], target: [[X + 8, 0, -8], [X + 8, 0, -8]], fov: 40, shadowC: [X + 8, 0, -8], shadowR: 60 }),
    S({ look: look(0.5), pos: [[X, 1.4, 7.5], [X, 1.4, 7.5]], target: [[X, 2.6, -6], [X, 2.6, -6]], fov: 50, shadowC: [X, 0, 0], shadowR: 25 }),
    S({ pos: [[X + 0.3, 1.6, 1.5], [X + 0.3, 1.6, 1.5]], target: [[X - 0.5, 2.2, -12], [X - 0.5, 2.2, -12]], fov: 66, shadowC: [X, 0, -6] }),
    S({ pos: [[23.6, 4.5, -14.6], [23.6, 4.5, -14.6]], target: [[21.4, 3.7, -8.5], [21.4, 3.7, -8.5]], fov: 62, shadowC: [X, 0, -12], shadowR: 12 }),
    S({ look: look(0.5), pos: [[X + 30, 26, 30], [X + 30, 26, 30]], target: [[X + 4, 2, -6], [X + 4, 2, -6]], fov: 44, shadowC: [24, 0, -10], shadowR: 50 }),
    S({ floorx: [0.3, 0.3], pos: [[X - 0.6, 1.3, -11.5], [X - 0.6, 1.3, -11.5]], target: [[X + 0.3, 0, -6.5], [X + 0.3, 0, -6.5]], fov: 58, shadowC: [X, 0, -6] }),
  ];
};
