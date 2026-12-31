// Storyboard-Standbilder Homepage-Film (je 1 s, Bild bei 0,5 s)
const DAWN = { elev: 9, azim: 120, turbidity: 3.5, rayleigh: 1.6, mie: 0.006, sunI: 3.0, sunColor: 0xffd6a8, hemiI: 0.5, exposure: 0.52, fog: 0xd9cfc6, fogD: 0.00016, envI: 1.0 };
const SUN = { elev: 30, azim: 140, turbidity: 2.6, rayleigh: 1.0, mie: 0.004, sunI: 3.2, sunColor: 0xfff2e2, hemiI: 0.55, exposure: 0.5, fog: 0xc6d4e4, fogD: 0.00018, envI: 1.0 };
const SUNB = { ...SUN, azim: 25 };
const INT = { ...SUNB, exposure: 0.4, hemiI: 0.25, intI: 1.0, fogD: 0.0001 };
export const DURATION = 14;
export const SHOTS = (c) => { const X = c.heroX0 + 4.3; const st = (o) => ({ dur: 1, fov: 46, ao: 0.9, ...o, pos: [o.pos, o.pos], target: [o.target, o.target] });
  return [
    st({ look: DAWN, pos: [X + 48, 30, -72], target: [26, 0, -8], fov: 40, shadowC: [24, 0, -8], shadowR: 60 }),                       // 1 Anflug Morgen
    st({ look: SUN, pos: [X + 7, 1.6, -27], target: [X - 1, 3.4, -15], fov: 44, shadowC: [X, 0, -14], shadowR: 25 }),                    // 2 Vorderseite
    st({ look: SUNB, pos: [50, 1.6, 12.5], target: [30, 2.8, 0], fov: 46, shadowC: [32, 0, -2], shadowR: 35 }),                             // 3 Rückseite Tore
    st({ look: SUN, clip: 6.2, pos: [28, 21, 13], target: [30, 0, -7.5], fov: 46, shadowC: [30, 0, -7], shadowR: 30 }),                 // 4 Puppenhaus
    st({ look: INT, doorOpen: 1, van: [-1.2, -1.2], vanLights: 1, pos: [X + 0.2, 1.5, -11.0], target: [X, 1.5, 0], fov: 58 }),      // 5 Transporter fährt ein
    st({ look: INT, doorOpen: 1, van: [-8.3, -8.3], pos: [X - 1.9, 1.65, -0.6], target: [X + 1.2, 1.1, -3.8], fov: 58,
       act: (lt, k, H) => H.fig.lager.pose({ x: 25.7, z: -2.4, ry: 2.2, carry: 1, walk: 1.3 }) }),                                       // 6 Ausladen
    st({ look: INT, doorOpen: 1, van: [-8.3, -8.3], pos: [22.9, 1.0, -1.3], target: [21.5, 2.2, -7.0], fov: 58,
       act: (lt, k, H) => H.fig.lager.pose({ x: 21.46, y: 0.04 + 2.78 * 0.42, z: -6.25, ry: Math.PI, walk: 0.5 }) }),                    // 7 Stiege rauf
    st({ look: INT, doorOpen: 1, pos: [X - 2.4, 4.4, -8.6], target: [X - 1.0, 3.4, -13], fov: 60 }),                                       // 8 Büro
    st({ look: INT, doorOpen: 1, pos: [X + 0.3, 4.2, -14.45], target: [X + 2.0, 3.7, -11.0], fov: 62 }),                                    // 9 WC + Kaffeeküche
    st({ look: INT, doorOpen: 1, floorx: [0.12, 0.12], pos: [X - 0.6, 4.0, -1.5], target: [X - 0.5, 0, -6.0], fov: 62 }), // 10 Fußbodenheizung
    st({ look: INT, pos: [30.3, 1.55, -2.3], target: [32.9, 0.95, -5.3], fov: 54 }),                                                         // 11 Physio
    st({ look: SUNB, pos: [23.5, 1.3, 9.5], target: [18.2, 1.6, 0], fov: 48, shadowC: [18, 0, 2], shadowR: 20,
       act: (lt, k, H, A) => { c.B1.tors[5].set(1); H.van.el.rotation.y = Math.PI; H.van.el.position.set(A.u5.tx, 0.04, 3.6); H.fig.el.pose({ hide: true }); } }), // 12 Elektriker fährt raus
    st({ look: INT, pos: [36.4, 1.7, -6.8], target: [39.0, 1.3, 2], fov: 56,
       act: (lt, k, H, A) => { c.B1.tors[2].set(1); H.van.paket.visible = true; H.van.paket.rotation.y = Math.PI; H.van.paket.position.set(A.u2.tx, 0.04, 7.4); H.fig.kurier.pose({ x: A.u2.tx - 0.4, z: -1.2, ry: Math.PI + 0.4, carry: 1, walk: 0.8 }); } }), // 13 Paketdienst
    st({ look: INT, pos: [39.9, 1.6, -14.3], target: [36.4, 1.1, -7.2], fov: 62 }),                                                         // 14 Büro unten (Glas)
  ]; };
