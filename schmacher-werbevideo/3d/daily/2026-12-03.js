// „Ton an! – So klingt deine Halle“ – ASMR/Sound-Design: Nahaufnahmen, jede Einstellung ein Geräusch
// (Tor surrt · Transporter rollt · Karton · Schritte auf der Stiege · Tastatur · Kaffeemaschine · Fußbodenheizung (still) ·
// Auto parkt vorne · Türklingel/Eingangstür) → Abendrückzug „Klingt nach deinem Betrieb?“. Einrichtung aus home.js.
import { SHOTS as HS } from './homefilm.js';
import { look } from './2026-11-24.js';
const SUNB = { elev: 30, azim: 25, turbidity: 2.6, rayleigh: 1.0, mie: 0.004, sunI: 3.2, sunColor: 0xfff2e2, hemiI: 0.55, exposure: 0.5, fog: 0xc6d4e4, fogD: 0.00018, envI: 1.0 };
const SUN = { ...SUNB, azim: 140 };
const INT = { ...SUNB, exposure: 0.4, hemiI: 0.25, intI: 1.0, fogD: 0.0001 };
export const DURATION = 36.5;
export const SHOTS = (c) => {
  const h = HS(c), X = c.heroX0 + 4.3, io = k => k * k * (3 - 2 * k), lin = k => k, out = k => 1 - Math.pow(1 - k, 3);
  const cl = k => Math.min(1, Math.max(0, k));
  const S = (o) => ({ ao: 0.9, ease: lin, shadowR: 16, ...o });
  return [
    S({ dur: 3, look: INT, door: [0.2, 2.8], van: [30, 30], pos: [[X - 0.6, 0.25, -3.2], [X - 0.5, 0.3, -2.8]], target: [[X + 0.2, 2.6, 0], [X + 0.2, 2.8, 0]], fov: 58, shadowC: [X, 0, -3] }),          // 1 Tor surrt hoch
    S({ dur: 3.5, look: INT, doorOpen: 1, van: [6, -8.3], vanEase: k => out(cl(k / 0.85)), vanLights: 1, pos: [[X - 1.9, 0.4, -5.6], [X - 1.8, 0.45, -5.9]], target: [[X - 0.2, 0.7, -1.5], [X + 0.3, 0.9, -9]], fov: 52, shadowC: [X, 0, -5] }), // 2 Transporter rollt rein
    { ...h[5], dur: 3.5, fov: 42, ease: lin, pos: [[X - 1.2, 1.45, -0.1], [X - 1.0, 1.4, -0.45]], target: [[X + 1.0, 1.25, -1.95], [X + 1.0, 1.2, -1.95]], act: (lt, k, H, A) => h[5].act(lt + 0.6, k, H, A) }, // 3 Karton ins Regal
    { ...h[6], dur: 3.5, fov: 48, ease: lin, pos: [[22.7, 0.5, -2.7], [22.5, 0.9, -3.4]], target: [[21.5, 1.0, -5.6], [21.5, 2.3, -7.6]], act: (lt, k, H, A) => h[6].act(lt * 1.1, k, H, A) },    // 4 Schritte auf der Stiege
    S({ dur: 3, look: INT, doorOpen: 1, pos: [[22.6, 4.2, -10.6], [23.0, 4.15, -11.3]], target: [[23.3, 3.5, -14.6], [23.5, 3.45, -14.6]], fov: 44, shadowC: [X, 0, -12], shadowR: 12 }),             // 5 Tastatur im Büro
    S({ dur: 3, look: INT, doorOpen: 1, pos: [[X + 0.4, 4.05, -13.3], [X + 0.75, 4.0, -12.9]], target: [[X + 1.7, 3.6, -11.3], [X + 1.75, 3.6, -11.25]], fov: 44, shadowC: [X, 0, -12], shadowR: 12 }), // 6 Kaffeemaschine
    S({ dur: 3.5, look: INT, doorOpen: 1, floorx: [0.6, 0.12], pos: [[X - 1.4, 0.35, -1.6], [X - 0.9, 0.3, -4.2]], target: [[X - 0.2, 0, -7], [X + 0.2, 0, -9.5]], fov: 52, shadowC: [X, 0, -6] }), // 7 Fußbodenheizung (lautlos)
    { ...h[15], dur: 4.5, fov: 46, ease: lin, pos: [[46.4, 1.3, -26.8], [45.4, 1.35, -25.8]], target: [[42.2, 1.3, -20.0], [40.4, 1.7, -16.2]] },                                                        // 8 Auto parkt vorne
    { ...h[16], dur: 3, fov: 50, ease: lin, pos: [[38.7, 1.55, -12.4], [38.9, 1.55, -12.7]], target: [[40.2, 1.4, -15.2], [40.2, 1.4, -15.2]] },                                                       // 9 Eingangstür
    S({ dur: 6, lookFn: k => look(0.66 + 0.26 * k), ease: io, litW: k => cl((k - 0.15) / 0.55), pos: [[X - 10, 1.5, -25], [X - 2, 7, -36], [X + 8, 15, -50]], target: [[X - 2, 3.2, -15], [X, 2.6, -13], [24, 0.5, -8]], fov: [48, 50], shadowC: [24, 0, -10], shadowR: 50 }), // 10 Abend – Rückzug
  ];
};
