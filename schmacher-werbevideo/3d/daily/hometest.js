const SUN = { elev: 30, azim: 140, turbidity: 2.6, rayleigh: 1.0, mie: 0.004, sunI: 3.2, sunColor: 0xfff2e2, hemiI: 0.55, exposure: 0.5, fog: 0xc6d4e4, fogD: 0.00018, envI: 1.0 };
const INT = { ...SUN, azim: 25, exposure: 0.42, hemiI: 0.25, intI: 1.0, fogD: 0.0001 };
export const DURATION = 9;
export const SHOTS = (c) => { const X = c.heroX0 + 4.3; const st = (o) => ({ dur: 1, fov: 50, ...o, pos: [o.pos, o.pos], target: [o.target, o.target] });
  return [
    st({ look: SUN, pos: [X + 10, 1.8, -34], target: [24, 3, -15], shadowC: [24, 0, -10], shadowR: 40 }),
    st({ look: { ...SUN, azim: 25 }, pos: [46, 2.2, 16], target: [26, 2.5, 0], shadowC: [24, 0, -4], shadowR: 40 }),
    st({ look: SUN, clip: 6.2, pos: [30, 26, 16], target: [28, 0, -7], fov: 42, shadowC: [28, 0, -7], shadowR: 30 }),
    st({ look: INT, doorOpen: 1, van: [-8.3, -8.3], pos: [X - 2.6, 1.7, -0.9], target: [X + 0.5, 1.4, -7], fov: 62, ao: 0.9 }),
    st({ look: INT, pos: [X - 2.4, 4.4, -8.6], target: [X - 1.0, 3.4, -13], fov: 62, ao: 0.9 }),
    st({ look: INT, pos: [29.4, 2.0, -0.7], target: [32.6, 0.8, -5], fov: 62, ao: 0.9 }),
    st({ look: INT, pos: [15.2, 1.8, -0.6], target: [18.8, 1.0, -5], fov: 62, ao: 0.9 }),
    st({ look: INT, pos: [36.0, 1.8, -0.8], target: [38.6, 1.0, -9], fov: 62, ao: 0.9 }),
    st({ look: INT, pos: [40.8, 1.6, -9.1], target: [37.0, 0.9, -13.5], fov: 62, ao: 0.9 }),
  ]; };
