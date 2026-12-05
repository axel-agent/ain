// „Eilmeldung: Die Fassade steht!“ – TV-Nachrichten-Format mit echten Fotos (Stand Dez.) + „Live-Schaltung“ ins Innere (Visualisierung).
// Nur die Innen-Einstellungen werden gerendert: 1 Halle (durchs offene Tor hinein, am Transporter vorbei), 2 Büro zum Fensterband.
const SUNB = { elev: 30, azim: 25, turbidity: 2.6, rayleigh: 1.0, mie: 0.004, sunI: 3.2, sunColor: 0xfff2e2, hemiI: 0.55, exposure: 0.5, fog: 0xc6d4e4, fogD: 0.00018, envI: 1.0 };
const INT = { ...SUNB, exposure: 0.42, hemiI: 0.28, intI: 1.05, fogD: 0.0001 };
export const DURATION = 12;
export const SHOTS = (c) => {
  const X = c.heroX0 + 4.3, io = k => k * k * (3 - 2 * k);
  const S = (o) => ({ ao: 0.9, ease: io, shadowR: 14, look: INT, doorOpen: 1, van: [-8.3, -8.3], ...o });
  return [
    S({ dur: 6.4, pos: [[X - 0.2, 1.7, 2.2], [X - 1.5, 1.8, -1.0], [X - 2.0, 2.1, -3.6]], target: [[X - 0.8, 1.8, -8], [X - 1.6, 2.2, -9], [X - 2.6, 3.0, -10]], fov: [62, 58], shadowC: [X, 0, -4] }),
    S({ dur: 5.6, pos: [[22.5, 4.2, -10.2], [23.2, 4.3, -11.6]], target: [[23.6, 4.1, -15], [24.4, 4.3, -15]], fov: [58, 54], shadowC: [X, 0, -12], shadowR: 12 }),
  ];
};
