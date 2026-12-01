// Homepage-Film „Eine Halle – viele Möglichkeiten“ (16:9). Teil 1 (0–96 s) enthält alles Wichtige + alle Wow-Momente,
// Teil 2 (96–128 s) vertieft. Endkarte wird im Schnitt angehängt. Bewegungen der Figuren/Fahrzeuge über act(lt, k, H, A).
import { look } from './2026-11-24.js';
const DAWN = { elev: 7, azim: 118, turbidity: 3.6, rayleigh: 1.7, mie: 0.006, sunI: 2.9, sunColor: 0xffcf9c, hemiI: 0.5, exposure: 0.54, fog: 0xdccfc2, fogD: 0.00016, envI: 1.0 };
const SUN = { elev: 30, azim: 140, turbidity: 2.6, rayleigh: 1.0, mie: 0.004, sunI: 3.2, sunColor: 0xfff2e2, hemiI: 0.55, exposure: 0.5, fog: 0xc6d4e4, fogD: 0.00018, envI: 1.0 };
const SUNB = { ...SUN, azim: 25 };
const INT = { ...SUNB, exposure: 0.4, hemiI: 0.25, intI: 1.0, fogD: 0.0001 };
const DUSK = k => look(0.64 + 0.3 * k);
export const DURATION = 129;
export const SHOTS = (c) => {
  const X = c.heroX0 + 4.3, io = k => k * k * (3 - 2 * k), lin = k => k, out = k => 1 - Math.pow(1 - k, 3);
  const S = (o) => ({ fov: 46, ao: 0.9, ease: io, shadowR: 30, ...o });
  const T = (n) => c.B1.tors[n];
  // Gehen entlang Weg mit Startzeit t0
  const walkP = (A, pts, lt, t0, speed = 1.2) => A.along(pts, Math.max(0, (lt - t0) * speed));
  return [
    // ---------------- Teil 1
    S({ dur: 7, look: DAWN, ease: out, pos: [[X + 95, 62, -150], [X + 40, 22, -64], [X + 15, 5.5, -33]], target: [[26, 0, -8], [26, 1, -10], [X, 3.2, -15]], fov: [40, 44], shadowC: [24, 0, -10], shadowR: 60 }),            // A1 Anflug
    S({ dur: 5, look: SUN, ease: lin, pos: [[X + 9, 1.6, -26], [X - 5, 1.7, -24.5]], target: [[X + 1, 3.4, -15], [X - 7, 3.4, -15]], fov: 44, shadowC: [X, 0, -14], shadowR: 25 }),                         // A2 Vorderseite
    S({ dur: 6, look: SUNB, pos: [[53, 3.0, -21], [57, 3.2, -6], [46, 1.8, 10]], target: [[44, 3, -15], [47, 2.6, -5], [30, 2.6, 0]], fov: 46, shadowC: [40, 0, -4], shadowR: 35,
       act: (lt, k, H, A) => { T(4).set(A.sm((lt - 3.5) / 2.4)); } }),                                                                                                                               // A3 Ecke → Rückseite, Tor 4 öffnet
    S({ dur: 8, look: SUN, clip: 6.2, ease: io, pos: [[33, 10, 12], [28, 21, 13.5]], target: [[31, 3, -4], [30, 0, -7.5]], fov: 46, shadowC: [30, 0, -7], shadowR: 30,
       act: (lt, k, H, A) => { T(2).set(1); T(4).set(1); H.fig.lager.pose({ ...walkP(A, [[25.0, -2.3], [25.95, -1.9], [25.0, -2.3], [25.95, -1.9]], lt, 0.2, 0.6), carry: 1 });
         H.fig.el.pose({ ...walkP(A, [[16.4, -1.9], [17.7, -2.4], [16.4, -1.9]], lt, 0, 0.5), carry: 1 }); H.fig.kurier.pose({ ...walkP(A, [[39.4, 1.0], [36.9, -2.0]], lt, 1.0, 0.9), carry: 1 }); } }), // A4 Puppenhaus
    S({ dur: 5, look: INT, door: [0.0, 2.0], van: [11, -8.3], vanEase: k => out(A_cl((k - 0.32) / 0.68)), vanLights: 1, pos: [[X + 0.4, 1.5, -11.4], [X + 0.2, 1.5, -10.6]], target: [[X, 1.6, 0], [X, 1.4, 0]], fov: 56, shadowC: [X, 0, -4], shadowR: 16 }), // B1 Transporter fährt ein
    S({ dur: 5, look: INT, doorOpen: 1, van: [-8.3, -8.3], ease: lin, pos: [[X - 1.9, 1.65, -0.4], [X - 1.4, 1.6, -0.9]], target: [[X + 1.2, 1.1, -3.6], [X + 1.5, 1.1, -3.2]], fov: 56, shadowC: [X, 0, -4], shadowR: 16,
       act: (lt, k, H, A) => { const p = lt < 1.3 ? { x: 25.0, z: -2.3, ry: Math.PI, carry: 1 } : lt < 3.4 ? { ...walkP(A, [[25.0, -2.3], [25.95, -1.85]], lt, 1.3, 0.6), carry: 1 } : { x: 25.95, z: -1.85, ry: Math.PI / 2, reach: A.sm((lt - 3.4) / 0.6) * 0.45, carry: lt < 4.2 ? 1 : 0 }; H.fig.lager.pose(p); } }), // B2 Ausladen
    S({ dur: 4, look: INT, doorOpen: 1, van: [-8.3, -8.3], ease: lin, pos: [[22.9, 1.0, -1.3], [22.6, 2.2, -2.6]], target: [[21.5, 2.0, -6.6], [21.5, 3.4, -8.4]], fov: 58, shadowC: [X, 0, -6], shadowR: 16,
       act: (lt, k, H, A) => { const z = -3.7 - lt * 1.15, y = 0.04 + 2.78 * A.cl((-4.5 - z) / 4.05); H.fig.lager.pose({ x: 21.46, y, z, ry: Math.PI, walk: lt * 1.7 }); } }),                        // B3 Stiege rauf
    S({ dur: 4, look: INT, doorOpen: 1, ease: lin, pos: [[X - 2.6, 4.4, -8.4], [X - 0.9, 4.45, -8.9]], target: [[X - 1.6, 3.4, -13.2], [X - 0.2, 3.4, -13.4]], fov: 60, shadowC: [X, 0, -12], shadowR: 12 }), // B4 Büro oben
    S({ dur: 3.5, look: INT, doorOpen: 1, ease: lin, pos: [[X + 0.1, 4.2, -14.45], [X + 0.6, 4.25, -14.3]], target: [[X + 1.6, 3.7, -11.2], [X + 2.2, 3.7, -10.9]], fov: 62, shadowC: [X, 0, -12], shadowR: 12 }), // B5 WC + Kaffeeküche
    S({ dur: 5.5, look: INT, doorOpen: 1, floorx: [1, 0.12], ease: lin, pos: [[X - 1.6, 3.9, -0.9], [X + 0.2, 4.2, -1.9]], target: [[X - 0.6, 0, -5.4], [X - 0.4, 0, -6.2]], fov: 62, shadowC: [X, 0, -6], shadowR: 16 }), // B6 Fußbodenheizung
    S({ dur: 4.5, look: INT, ease: lin, pos: [[14.9, 1.7, -0.5], [15.4, 1.6, -1.0]], target: [[18.6, 1.1, -4.6], [18.9, 1.1, -4.2]], fov: 58, shadowC: [17, 0, -4], shadowR: 14,
       act: (lt, k, H, A) => { const p = lt < 3.3 ? { ...walkP(A, [[16.0, -1.7], [17.75, -2.35]], lt, 0.6, 0.75), carry: 1 } : { x: 17.75, z: -2.35, ry: Math.PI - 0.5, reach: A.sm((lt - 3.3) / 0.5) * 0.3, carry: lt < 4.0 ? 1 : 0 }; H.fig.el.pose(p); } }), // C1 Elektriker lädt
    S({ dur: 4.5, look: SUNB, ease: lin, pos: [[23.8, 1.3, 9.8], [22.6, 1.4, 10.4]], target: [[18.2, 1.6, 0], [18.2, 1.4, 4]], fov: 48, shadowC: [18, 0, 3], shadowR: 20,
       act: (lt, k, H, A) => { T(5).set(A.sm(lt / 1.6)); H.fig.el.pose({ hide: true }); H.van.el.rotation.y = Math.PI; H.van.el.position.set(A.u5.tx, 0.04, A.lerp(-2.6, 15, Math.pow(A.cl((lt - 1.4) / 3.6), 1.8))); } }), // C2 raus zum Kunden
    S({ dur: 6, look: INT, ease: lin, pos: [[29.6, 1.6, -1.2], [30.6, 1.5, -2.2]], target: [[32.8, 0.95, -5.6], [33.0, 0.9, -5.4]], fov: 54, shadowC: [31, 0, -5], shadowR: 14 }),             // D1 Physiotherapie
    S({ dur: 7, look: INT, ease: lin, pos: [[36.6, 1.7, -7.2], [36.2, 1.65, -6.2]], target: [[39.0, 1.4, 2], [38.6, 1.3, 2]], fov: 56, shadowC: [38, 0, -2], shadowR: 16,
       act: (lt, k, H, A) => { T(2).set(A.sm((lt - 0.2) / 2.4)); H.van.paket.visible = true; H.van.paket.rotation.y = 0; H.van.paket.position.set(A.u2.tx + 0.2, 0.04, A.lerp(17, 2.0, A.sm(lt / 3.2)));
         if (lt > 3.6) H.fig.kurier.pose({ ...walkP(A, [[A.u2.tx + 1.5, 2.2], [A.u2.tx - 0.3, 0.2], [36.9, -2.0]], lt, 3.6, 1.1), carry: 1 }); H.fig.lager2.pose({ x: 40.05, z: -5.4, ry: Math.PI / 2, reach: 0.35 }); } }), // E1 Paketdienst
    S({ dur: 4, look: INT, ease: lin, pos: [[39.9, 1.6, -14.3], [39.5, 1.6, -14.0]], target: [[36.4, 1.1, -7.2], [36.6, 1.1, -7.0]], fov: 60, shadowC: [38, 0, -10], shadowR: 14,
       act: (lt, k, H, A) => { T(2).set(1); H.fig.kurier.pose(lt < 1.2 ? { x: 36.9, z: -2.0, ry: Math.PI + 0.6, carry: 1, reach: 0.0 } : { ...walkP(A, [[36.9, -2.0], [38.6, 0.6]], lt, 1.2, 1.1) }); if (lt > 1.2) H.recv.forEach(b => b.visible = true); } }), // E2 Büro unten (Glas)
    S({ dur: 6, look: SUN, ease: lin, pos: [[47.5, 1.8, -31.5], [45.2, 1.7, -29.0]], target: [[42, 1.0, -20], [40.6, 1.5, -15.6]], fov: 46, shadowC: [41, 0, -19], shadowR: 14,
       act: (lt, k, H, A) => { const p = A.along([[60, -20.4], [44.4, -20.4], [42.1, -20.1], [41.6, -19.4]], 18.7 * (1 - Math.pow(1 - A.cl(lt / 3.4), 2.2))); H.car.visible = true; H.car.position.set(p.x, 0.03, p.z); H.car.rotation.y = p.ry;
         if (lt > 3.7) H.fig.kunde.pose(A.along([[40.55, -19.6], [40.3, -17.2], [40.17, -15.5]], (lt - 3.7) * 1.25)); } }),                                                       // E4 Kunde parkt vorne
    S({ dur: 4, look: INT, ease: lin, pos: [[36.9, 1.6, -10.8], [37.2, 1.6, -11.2]], target: [[40.2, 1.3, -15], [40.2, 1.3, -15]], fov: 58, shadowC: [38, 0, -12], shadowR: 10,
       act: (lt, k, H, A) => { A.door2(A.sm(lt / 0.9) * (1 - A.sm((lt - 3.0) / 0.9))); H.fig.kunde.pose(A.along([[40.17, -15.6], [40.0, -14.4], [39.4, -13.6]], Math.max(0, lt - 0.5) * 1.1));
         H.fig.buero2.pose(lt < 1.3 ? { x: 36.8, z: -13.0, ry: Math.PI, sit: 1, look: A.sm(lt / 1.0) * -1.2 } : { x: 37.6, z: -13.1, ry: Math.PI / 2 + 0.2, reach: A.sm((lt - 2.4) / 0.6) * 0.3 }); H.car.visible = true; H.car.position.set(41.6, 0.03, -19.4); H.car.rotation.y = Math.PI * 0; } }), // E5 Kunde kommt durch die Vordertür
    S({ dur: 8, look: SUN, ease: io, pos: [[X + 8, 9, -38], [X + 2, 24, -62]], target: [[X - 2, 2, -12], [24, 0, -8]], fov: 46, shadowC: [24, 0, -8], shadowR: 50 }),                                  // F1 Fakten (Luft)
    // ---------------- Teil 2: Vertiefung
    S({ dur: 6, look: INT, ease: lin, pos: [[22.4, 4.4, -9.4], [25.4, 4.5, -9.8]], target: [[23.2, 3.6, -14.6], [26.2, 3.5, -13.4]], fov: 60, shadowC: [X, 0, -12], shadowR: 12 }),               // G1 Büro ausführlich
    S({ dur: 5, look: INT, doorOpen: 1, pos: [[X + 0.4, 0.5, -1.0], [X + 0.4, 2.4, -1.7]], target: [[X - 0.6, 3.6, -9], [X - 0.6, 5.6, -10]], fov: 62, shadowC: [X, 0, -6], shadowR: 16,
       act: (lt, k, H) => H.fig.lager.pose({ x: 25.95, z: -6.0, ry: Math.PI / 2, reach: 0.4 }) }), // G2 Raumhöhe
    S({ dur: 6, look: SUN, ease: lin, pos: [[47, 7, -31], [12, 7, -31]], target: [[41, 1, -17], [6, 1, -17]], fov: 46, shadowC: [24, 0, -18], shadowR: 40 }),                                          // G3 Parkplätze / Front
    S({ dur: 6, look: SUN, ease: lin, pos: [[X - 25, 12, -56], [X + 20, 12, -59]], target: [[X - 10, 2, 20], [X + 10, 2, 20]], fov: 44, shadowC: [24, 0, -8], shadowR: 55 }),                                    // G4 Lage / Karawanken
    S({ dur: 9, lookFn: DUSK, ease: io, litW: k => A_cl((k - 0.3) / 0.5), pos: [[X + 6, 2.0, -27], [X + 14, 9, -42], [X + 22, 20, -60]], target: [[X, 3.4, -15], [X - 2, 2.5, -12], [24, 0, -8]], fov: [44, 46], shadowC: [24, 0, -10], shadowR: 50 }), // H1 Abend-Finale
  ];
};
const A_cl = k => Math.min(1, Math.max(0, k));
