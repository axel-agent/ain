// „Montag. 7 Uhr. Los geht's.“ – Beat-Schnitt: 21 harte Schnitte im 120-BPM-Takt (Sonne, blauer Himmel)
// Jede Einstellung 1–2 Beats lang, schnelle Bewegungen; in der Mitte ein Speed-Ramp-Schwenk vom Büro hinunter;
// Schluss: langer Kran-Rückzug über die ganze Anlage.
const SUN = { elev: 34, azim: 150, turbidity: 2.4, rayleigh: 1.0, mie: 0.004, sunI: 3.3, sunColor: 0xfff4e6, hemiI: 0.55, exposure: 0.5, fog: 0xc6d4e4, fogD: 0.00018, envI: 1.0 };
const SUNB = { ...SUN, azim: 25 };
const INT = { ...SUNB, exposure: 0.42, hemiI: 0.25, intI: 1.0, fogD: 0.0001 };
const NX = n => 48.5 - ((n - 1) * 6.928 + 0.62);
export const DURATION = 31;
export const SHOTS = (c) => {
  const X = c.heroX0 + 4.3, V = [-8.3, -8.3], lin = k => k, out = k => 1 - Math.pow(1 - k, 3), ramp = k => 1 - Math.pow(1 - k, 4), io = k => k * k * (3 - 2 * k);
  const S = (o) => ({ fov: 58, pfov: 0.8, ease: lin, shadowC: [X, 0, -6], shadowR: 22, ...o });
  return [
    S({ dur: 1.5, look: SUN, pos: [[X + 2, 1.6, -40], [X + 1, 2.0, -28]], target: [[X, 3.4, -15], [X, 3.6, -15]], fov: 48 }),                                   // 1 Anflug Bürofront
    S({ dur: 1, look: SUN, pos: [[X - 6, 0.6, -20], [X + 2, 0.7, -20]], target: [[X - 4, 4.5, -15], [X + 4, 4.5, -15]], fov: 66 }),                              // 2 tief, Gleitfahrt
    S({ dur: 1, look: SUN, ease: out, pos: [[NX(4) + 0.1, 3.3, -15.8], [NX(4) - 1.2, 3.0, -19]], target: [[NX(4), 3.25, -15], [NX(4), 3.2, -15]], fov: [30, 50] }), // 3 Hausnummer
    S({ dur: 1, look: SUN, ease: out, pos: [[X + 10, 32, -42], [X + 6, 17, -30]], target: [[24, 0, -8], [24, 0, -8]], fov: 50, shadowC: [24, 0, -8], shadowR: 45 }), // 4 Luft-Sturz
    S({ dur: 1, look: SUNB, pos: [[X + 13, 1.4, 9], [X + 9, 1.4, 8]], target: [[X - 6, 2.8, 0], [X - 8, 2.8, 0]] }),                                             // 5 Torseite
    S({ dur: 2, look: SUNB, door: [0.05, 1.8], van: V, ease: io, pos: [[X, 1.6, 9.5], [X, 1.5, 6.2]], target: [[X, 2.5, 0], [X, 2.3, -4]] }),                    // 6 Tor auf
    S({ dur: 1, look: INT, doorOpen: 1, van: V, pos: [[X - 1.0, 0.45, -1.2], [X - 1.0, 0.5, -3.0]], target: [[X - 2.0, 1.6, -12], [X - 2.0, 1.8, -12]], fov: 70, ao: 0.9 }), // 7 bodennah rein
    S({ dur: 1, look: INT, doorOpen: 1, van: V, pos: [[X - 2.9, 1.2, -4.2], [X - 2.9, 1.4, -6.0]], target: [[X, 1.0, -9], [X, 1.0, -9.5]], fov: 62, ao: 0.9 }),     // 8 Transporter
    S({ dur: 1, look: INT, doorOpen: 1, van: V, pos: [[X - 1.6, 1.2, -6.6], [X - 1.6, 1.3, -7.6]], target: [[X - 1.6, 6, -12], [X - 1.2, 6, -12.5]], fov: 72, ao: 0.9 }), // 9 Blick hinauf
    S({ dur: 1, look: INT, doorOpen: 1, van: V, pos: [[22.35, 1.8, -4.4], [22.3, 3.7, -7.6]], target: [[22.3, 3.2, -9], [22.4, 4.4, -11]], fov: 64, ao: 0.9 }),       // 10 Stiege hinauf
    S({ dur: 2, look: INT, doorOpen: 1, van: V, ease: ramp, pos: [[X - 2.4, 4.6, -13.6], [X - 0.6, 4.1, -9.2]], target: [[X - 1.6, 4.4, -15], [X, 1.0, -1]], fov: 64, ao: 0.9 }), // 11 Speed-Ramp Büro → Halle
    S({ dur: 1, look: INT, doorOpen: 1, van: V, pos: [[22.4, 4.15, -12.6], [22.6, 4.2, -11.6]], target: [[23.8, 3.85, -13.8], [24.0, 3.85, -13.4]], fov: 52, ao: 0.9 }), // 12 Schreibtisch
    S({ dur: 1, look: INT, doorOpen: 1, van: V, pos: [[X - 1.4, 4.4, -11], [X + 0.4, 4.4, -11.6]], target: [[X - 0.6, 4.3, -15], [X + 0.6, 4.3, -15]], fov: 60, ao: 0.9 }), // 13 Fensterband
    S({ dur: 1, look: INT, doorOpen: 1, van: V, floorx: [1, 0.12], pos: [[X - 1.6, 3.8, -0.9], [X + 0.4, 4.2, -2.0]], target: [[X - 0.6, 0, -5.4], [X - 0.4, 0, -6.2]], fov: 66, ao: 0.85 }), // 14 Röntgen-Heizung
    S({ dur: 1, look: SUN, pos: [[44, 2.1, -21.5], [34, 2.1, -21.5]], target: [[46.5, 3, -15], [36.5, 3, -15]], fov: 54, shadowC: [38, 0, -16], shadowR: 24 }),   // 15 Front schnell
    S({ dur: 2, look: SUNB, doorOpen: 1, van: [-3.0, 9], vanRy: Math.PI, vanEase: io, pos: [[X + 5.5, 0.8, 13], [X + 4.5, 0.9, 12]], target: [[X, 1.5, 0], [X, 1.4, 4]], fov: 56, shadowC: [X, 0, 4] }), // 16 Transporter raus
    S({ dur: 1, look: SUN, pos: [[X + 9, 0.5, -17.5], [X + 6.5, 0.6, -19.5]], target: [[X + 1, 5.5, -15], [X, 5.5, -15]], fov: 64, shadowC: [X, 0, -16] }),        // 17 Ecke von unten
    S({ dur: 1, look: INT, doorOpen: 1, van: V, pos: [[X + 0.6, 4.8, -9.0], [X - 0.6, 4.8, -9.0]], target: [[X, 0.4, -2.5], [X - 0.4, 0.4, -2.5]], fov: 66, ao: 0.9 }), // 18 Galerie-Blick
    S({ dur: 1, look: INT, doorOpen: 1, pos: [[X - 2.2, 1.6, -7.0], [X - 2.2, 1.6, -5.0]], target: [[X - 1.5, 1.8, 6], [X - 1.5, 1.8, 6]], fov: 62, ao: 0.9 }),       // 19 von innen raus ins Licht
    S({ dur: 1, look: SUN, pos: [[X + 22, 12, 30], [X + 25, 17, 35]], target: [[24, 0, -7], [24, 0, -7]], fov: 46, shadowC: [24, 0, -8], shadowR: 50 }),          // 20 Totale mit Bergen
    S({ dur: 7.5, look: SUN, ease: io, pos: [[X + 3, 1.2, -20], [X + 12, 10, -36], [X + 16, 26, -58]], target: [[X, 3.6, -15], [X - 2, 2, -12], [24, 0, -8]], fov: [56, 46], shadowC: [24, 0, -10], shadowR: 50 }), // 21 Kran zurück
  ];
};
