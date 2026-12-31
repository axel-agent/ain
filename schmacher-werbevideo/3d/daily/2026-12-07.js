// „Akte Ebenthal“ – Krimi/Film-noir: Beweisfotos bei Nacht (Standbilder) für die Ermittlerwand
// 1 Halle innen beleuchtet (vom Tor) · 2 Büro bei Nacht · 3 Fußbodenheizung (Röntgen) · 4 Anlage von oben bei Nacht · 5 Bürofront bei Nacht
import { look } from './2026-11-24.js';
const NIGHT = look(1), INTD = { ...look(1), exposure: 0.5, fogD: 0.0002, bloom: 0.22 }, INTN = { ...look(1), exposure: 1.0, fogD: 0.0002, bloom: 0.3 };
export const DURATION = 5;
export const SHOTS = (c) => {
  const X = c.heroX0 + 4.3;
  const S = (o) => ({ dur: 1, ao: 0.9, ease: k => k, shadowR: 14, look: INTN, doorOpen: 1, van: [-8.3, -8.3], ...o });
  return [
    S({ pos: [[X + 0.4, 1.7, 4.5], [X + 0.4, 1.7, 4.5]], target: [[X - 0.6, 2.4, -8], [X - 0.6, 2.4, -8]], fov: 56, shadowC: [X, 0, -4] }),
    S({ look: INTD, pos: [[23.6, 4.35, -10.3], [23.6, 4.35, -10.3]], target: [[24.4, 4.1, -15], [24.4, 4.1, -15]], fov: 60, shadowC: [X, 0, -12], shadowR: 12 }),
    S({ look: INTD, floorx: [0.6, 0.6], van: [30, 30], pos: [[X - 1.2, 1.0, -1.0], [X - 1.2, 1.0, -1.0]], target: [[X + 0.2, 0, -8], [X + 0.2, 0, -8]], fov: 58, shadowC: [X, 0, -6] }),
    S({ look: NIGHT, litW: k => 1, pos: [[X + 14, 26, 18], [X + 14, 26, 18]], target: [[X - 2, 0, -8], [X - 2, 0, -8]], fov: 50, shadowC: [24, 0, -10], shadowR: 50 }),
    S({ look: NIGHT, litW: k => 1, pos: [[34, 2.0, -24], [34, 2.0, -24]], target: [[26, 3.4, -15], [26, 3.4, -15]], fov: 56, shadowC: [24, 0, -15], shadowR: 25 }),
  ];
};
