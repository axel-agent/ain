// „Das Rezept für deinen Betrieb“ – Kochshow-Parodie: Zutaten-Fotos (Standbilder bei Tag)
// 1 Halle schräg von der Galerie · 2 Sektionaltor von innen offen · 3 Büro zum Fensterband · 4 Fußbodenheizung nah · 5 Anlage mit Karawanken
import { look } from './2026-11-24.js';
const SUNB = { elev: 30, azim: 25, turbidity: 2.6, rayleigh: 1.0, mie: 0.004, sunI: 3.2, sunColor: 0xfff2e2, hemiI: 0.55, exposure: 0.5, fog: 0xc6d4e4, fogD: 0.00018, envI: 1.0 };
const INT = { ...SUNB, exposure: 0.42, hemiI: 0.28, intI: 1.05, fogD: 0.0001 };
export const DURATION = 5;
export const SHOTS = (c) => {
  const X = c.heroX0 + 4.3;
  const S = (o) => ({ dur: 1, ao: 0.9, ease: k => k, shadowR: 14, look: INT, doorOpen: 1, van: [-8.3, -8.3], ...o });
  return [
    S({ pos: [[X + 1.7, 5.3, -9.6], [X + 1.7, 5.3, -9.6]], target: [[X - 1.5, 1.0, -2], [X - 1.5, 1.0, -2]], fov: 64, shadowC: [X, 0, -6] }),
    S({ van: [30, 30], pos: [[X - 0.4, 1.5, -10], [X - 0.4, 1.5, -10]], target: [[X + 0.2, 2.2, 2], [X + 0.2, 2.2, 2]], fov: 60, shadowC: [X, 0, -4] }),
    S({ pos: [[22.3, 4.4, -11.0], [22.3, 4.4, -11.0]], target: [[24.6, 4.3, -15], [24.6, 4.3, -15]], fov: 58, shadowC: [X, 0, -12], shadowR: 12 }),
    S({ floorx: [0.7, 0.7], van: [30, 30], pos: [[X + 0.5, 0.45, -3.5], [X + 0.5, 0.45, -3.5]], target: [[X - 0.5, 0, -8], [X - 0.5, 0, -8]], fov: 56, shadowC: [X, 0, -6] }),
    S({ look: look(0.5), pos: [[X - 20, 14, 26], [X - 20, 14, 26]], target: [[X + 2, 2, -8], [X + 2, 2, -8]], fov: 48, shadowC: [24, 0, -10], shadowR: 50 }),
  ];
};
