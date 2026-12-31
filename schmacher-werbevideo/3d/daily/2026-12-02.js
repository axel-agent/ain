// „Wer wird dein Nachbar?“ – Wimmelbild/Nachbarschaft: Röntgenblick ohne Dach auf die Reihe, dann Besuch bei
// den Betrieben nebeneinander (Elektriker · Handel/Lager · Physiotherapie · Büro + Versand · Kunde vorne);
// Schluss: Rückzug über das offene Puppenhaus „Wer wird dein Nachbar?“. Nutzt die Einrichtung aus home.js.
import { SHOTS as HS } from './homefilm.js';
const SUN = { elev: 34, azim: 150, turbidity: 2.4, rayleigh: 1.0, mie: 0.004, sunI: 3.2, sunColor: 0xfff2e2, hemiI: 0.58, exposure: 0.5, fog: 0xc6d4e4, fogD: 0.00016, envI: 1.0 };
export const DURATION = 32;
export const SHOTS = (c) => {
  const h = HS(c), io = k => k * k * (3 - 2 * k), lin = k => k;
  const doll = h[3].act; // Figuren im Puppenhaus
  const S = (o) => ({ ao: 0.9, ease: io, shadowR: 30, ...o });
  return [
    S({ dur: 5, look: SUN, clip: 2.55, ease: lin, pos: [[44, 19, 2.5], [40, 16.5, 0.5]], target: [[30, 0, -4], [28, 0, -4.5]], fov: 54, shadowC: [31, 0, -7], shadowR: 32, act: doll }),   // 1 Hook: Dach weg
    { ...h[10], dur: 4, fov: 64 },                                                                                                                                                        // 2 Elektriker
    { ...h[5], dur: 4.5, fov: 64 },                                                                                                                                                       // 3 Handel/Lager
    { ...h[12], dur: 4, fov: 62 },                                                                                                                                                        // 4 Physio
    { ...h[13], dur: 6, fov: 64 },                                                                                                                                                        // 5 Paketdienst / Büro + Lager
    { ...h[16], dur: 4, fov: 64 },                                                                                                                                                        // 6 Kunde vorne
    S({ dur: 4.5, look: SUN, clip: 2.55, pos: [[37, 11, 3], [45, 29, 9]], target: [[32, 0, -4], [28, 0, -6]], fov: 54, shadowC: [28, 0, -7], shadowR: 45, act: doll }),               // 7 Rückzug: alle Nachbarn
  ];
};
