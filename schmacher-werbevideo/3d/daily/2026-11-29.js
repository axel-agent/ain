// „Der Adventkalender“ – 1. Advent: das Sektionaltor als größtes Türchen (winter=1, Abenddämmerung)
//  A 0–7     hinter dem Kalender-Türchen: Sinkflug im Schneetreiben auf die beleuchtete Torseite
//  B 7–12.5  schräg von links: das Sektionaltor öffnet sich wie ein Türchen, warmes Licht
//  C 12.5–18 innen: seitliche Fahrt durch die Halle, Blick zur Lagerbühne
//  D 18–23.5 oben im Büro: Blick übers Geländer hinunter durchs offene Tor in den Schnee
//  E 23.5–31 Bürofront bei Nacht, Kamera steigt auf: ganze Anlage im Schnee
const DUSK = { elev: -2.0, azim: 235, turbidity: 5, rayleigh: 3.0, mie: 0.005, sunI: 0.0, hemiI: 0.40, hemiSky: 0x93a9d4, exposure: 1.05, fog: 0xa6b4cc, fogD: 0.0032, envI: 1.4, night: 1, intI: 1.5, bloom: 0.45 };
const INT = { ...DUSK, exposure: 0.95, fogD: 0.0002, bloom: 0.28 };
export const DURATION = 31;
export const SHOTS = (c) => {
  const X = c.heroX0 + 4.3, io = k => k * k * (3 - 2 * k);
  return [
    { dur: 7, look: DUSK, ease: k => 1 - Math.pow(1 - k, 2), pos: [[X + 22, 24, 46], [X + 5, 4.5, 17]], target: [[24, 0, -6], [X, 2.4, 0]], fov: 50, pfov: 0.78, shadowC: [24, 0, -4], shadowR: 40 },
    { dur: 5.5, look: DUSK, door: [0.6, 4.0], ease: io, pos: [[X - 6, 1.5, 10], [X - 1.2, 1.5, 6.5]], target: [[X, 2.4, 0], [X + 0.2, 2.4, -6]], fov: 56, pfov: 0.8, shadowC: [X, 0, 0], shadowR: 22 },
    { dur: 5.5, look: INT, doorOpen: 1, snow: false, ease: io, pos: [[X - 2.6, 1.7, -2.0], [X + 1.2, 2.0, -2.4]], target: [[X + 0.4, 2.4, -12], [X - 1.0, 2.8, -12]], fov: 66, pfov: 0.8, shadowC: [X, 0, -6], shadowR: 12, ao: 0.9 },
    { dur: 5.5, look: INT, doorOpen: 1, ease: io, pos: [[X - 2.4, 4.4, -13.6], [X - 0.8, 4.5, -13.4]], target: [[X - 1.2, 2.0, -3], [X - 0.4, 1.6, -1]], fov: 62, pfov: 0.8, shadowC: [X, 0, -8], shadowR: 12, ao: 0.9 },
    { dur: 7.5, look: DUSK, doorOpen: 1, ease: io, pos: [[X + 3, 1.8, -24], [X + 10, 9, -38], [X + 14, 20, -52]], target: [[X, 3.4, -15], [X - 1, 2.5, -12], [24, 1, -9]], fov: [52, 46], pfov: 0.78, shadowC: [24, 0, -12], shadowR: 45 },
  ];
};
