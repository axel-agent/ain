// Facebook-Post „Lager groß“: breite Innenansichten mit Regalen + Galerie
const SUNB = { elev: 30, azim: 25, turbidity: 2.6, rayleigh: 1.0, mie: 0.004, sunI: 3.2, sunColor: 0xfff2e2, hemiI: 0.55, exposure: 0.5, fog: 0xc6d4e4, fogD: 0.00018, envI: 1.0 };
const INT = { ...SUNB, exposure: 0.44, hemiI: 0.3, intI: 1.1, fogD: 0.0001 };
export const DURATION = 3;
export const SHOTS = (c) => {
  const X = c.heroX0 + 4.3;
  const S = (o) => ({ dur: 1, ao: 0.9, ease: k => k, shadowR: 14, look: INT, doorOpen: 1, van: [30, 30], ...o });
  return [
    S({ pos: [[X - 1.7, 2.3, -0.6], [X - 1.7, 2.3, -0.6]], target: [[X + 1.6, 2.6, -9], [X + 1.6, 2.6, -9]], fov: 62, shadowC: [X, 0, -7] }),
    S({ pos: [[X - 1.5, 1.7, -2.0], [X - 1.5, 1.7, -2.0]], target: [[X + 0.6, 2.9, -12], [X + 0.6, 2.9, -12]], fov: 66, shadowC: [X, 0, -7] }),
    S({ pos: [[X - 1.0, 5.0, -9.4], [X - 1.0, 5.0, -9.4]], target: [[X + 0.6, 1.2, -2.5], [X + 0.6, 1.2, -2.5]], fov: 66, shadowC: [X, 0, -7] }),
  ];
};
