// „Dein Name hier.“ – das Fassadenschild wird zur Bühne: blinkender Cursor, Name wird getippt,
// Spielautomat rattert durch Branchen, landet auf „DEIN BETRIEB“; dann Rückzug zur Anlage, Tor, Halle, Büro
// („Dein …“-Motiv); Schluss: Anflug zurück aufs Schild „DEIN NAME?“.
const GOLD = { elev: 20, azim: 115, turbidity: 3.2, rayleigh: 1.4, mie: 0.006, sunI: 3.2, sunColor: 0xffe2bf, hemiI: 0.5, exposure: 0.5, fog: 0xd6d2cc, fogD: 0.00018, envI: 1.0 };
const GOLDB = { ...GOLD, azim: 20 };
const INT = { ...GOLDB, exposure: 0.42, hemiI: 0.25, intI: 1.0, fogD: 0.0001 };
export const DURATION = 32;
const SP = [48.5, 4.4, -12.2];
const TRADES = ['ELEKTRO', 'ONLINESHOP', 'INSTALLATEUR', 'HAUSBETREUUNG', 'LOGISTIK', 'HANDEL', 'TISCHLEREI', 'START-UP', 'DIENSTLEISTUNG'];
const type = (txt, t0, cps, lt) => txt.slice(0, Math.max(0, Math.min(txt.length, Math.floor((lt - t0) * cps))));
const blink = lt => Math.floor(lt * 2.2) % 2 === 0;
// Schild-Ablauf Einstellung 1 (0–6.5 s)
function sign1(lt) {
  if (lt < 1.3) return { t: '', cur: blink(lt) };
  if (lt < 2.6) return { t: type('DEIN NAME', 1.3, 9, lt), cur: true };
  if (lt < 3.0) return { t: 'DEIN NAME', cur: blink(lt) };
  if (lt < 5.6) { // Spielautomat: erst schnell, dann langsamer
    const u = (lt - 3.0) / 2.6, pos = TRADES.length * (1 - Math.pow(1 - u, 2.2)); const i = Math.floor(pos), f = pos - i;
    return { t: TRADES[Math.min(i, TRADES.length - 1)], dy: -f * f * 260, size: 280 };
  }
  return { t: 'DEIN BETRIEB', sub: 'KLAGENFURT-EBENTHAL', size: 280 };
}
const fin = () => ({ t: 'DEIN BETRIEB', sub: 'KLAGENFURT-EBENTHAL', size: 280 });
function sign7(lt) { // Schluss: Schild wird wieder leer, „DEIN NAME?“ wird getippt
  if (lt < 1.2) return fin();
  if (lt < 1.7) return { t: '', cur: true };
  return { t: type('DEIN NAME?', 1.7, 8, lt), cur: blink(lt) };
}
export const SHOTS = (c) => {
  const X = c.heroX0 + 4.3, V = [-8.3, -8.3], io = k => k * k * (3 - 2 * k), lin = k => k, out = k => 1 - Math.pow(1 - k, 3);
  const S = (o) => ({ fov: 52, pfov: 0.8, ease: io, shadowC: [X, 0, -6], shadowR: 22, ...o });
  return [
    S({ dur: 6.5, look: GOLD, ease: lin, signFn: sign1, pos: [[54.4, 2.6, -8.8], [53.4, 3.3, -10.4]], target: [[48.5, 4.6, -12.0], [48.5, 4.5, -12.1]], fov: 44, shadowC: [48, 0, -10], shadowR: 20 }), // 1 Schild nah
    S({ dur: 5.0, look: GOLD, signFn: fin, pos: [[53.4, 3.3, -10.4], [60, 6.5, -22], [64, 11, -33]], target: [[48.5, 4.5, -12.1], [46, 3.6, -11], [36, 1.5, -8]], fov: [44, 50], shadowC: [40, 0, -10], shadowR: 40 }), // 2 Rückzug, Anlage
    S({ dur: 4.5, look: GOLDB, signFn: fin, door: [0.4, 3.6], van: V, pos: [[X + 4, 1.5, 11], [X + 0.5, 1.6, 6.5]], target: [[X, 2.6, 0], [X, 2.2, -4]] }),              // 3 Dein Tor
    S({ dur: 4.5, look: INT, doorOpen: 1, van: V, pos: [[X - 2.6, 1.7, -2.0], [X + 1.2, 2.0, -2.4]], target: [[X - 1.5, 1.6, -10], [X - 0.5, 2.2, -11]], fov: 62, ao: 0.9 }), // 4 Deine Halle
    S({ dur: 3.5, look: INT, doorOpen: 1, van: V, pos: [[22.35, 1.8, -4.4], [22.3, 3.7, -7.6]], target: [[22.3, 3.2, -9], [22.4, 4.4, -11]], fov: 62, ao: 0.9 }),        // 5 Stiege rauf
    S({ dur: 3.5, look: INT, doorOpen: 1, van: V, pos: [[X - 2.4, 4.4, -13.6], [X - 0.8, 4.5, -13.4]], target: [[X - 1.0, 4.2, -9], [X + 0.5, 3.6, -8]], fov: 62, ao: 0.9 }), // 6 Dein Büro
    S({ dur: 4.5, look: GOLD, signFn: sign7, pos: [[66, 14, -2], [58, 6.5, -8], [54.2, 4.5, -11.9]], target: [[36, 0, -8], [48.5, 4, -11.5], SP], fov: [50, 42], shadowC: [46, 0, -10], shadowR: 30 }), // 7 Anflug zurück aufs Schild
  ];
};
