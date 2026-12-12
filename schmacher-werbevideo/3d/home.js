// Homepage-Film „Eine Halle – viele Möglichkeiten“: zusätzliche eingerichtete Einheiten, stilisierte Figuren, Fahrzeuge.
// Einheiten: 4 = Handel/Lager (vorhandene Einrichtung Film 2), 3 = Physiotherapie, 5 = Elektriker, 2 = Büro unten + oben, Lager hinten, Paketdienst.
let T, S, Mx, C;
export const H = { fig: {}, van: {}, unit: {} };
// Vordertür Einheit 2 auf (0..1), nach innen
export function door2(o) { H.door2.visible = true; H.doorHidden.forEach(m => m.visible = false); H.door2.rotation.y = -Math.PI / 2 * 0.85 * o; }
const mat = (c, r = 0.6, m = 0) => new T.MeshStandardMaterial({ color: c, roughness: r, metalness: m });
function bx(g, w, h, d, m, x, y, z, cast = true) { const o = new T.Mesh(new T.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; g.add(o); return o; }
function cy(g, rt, rb, h, m, x, y, z, seg = 24) { const o = new T.Mesh(new T.CylinderGeometry(rt, rb, h, seg), m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; g.add(o); return o; }
export const unitGeo = n => {
  const hx0 = 48.5 - n * (48.5 / 7), hx1 = hx0 + 48.5 / 7, x0 = hx0 + 0.12, x1 = hx1 - 0.12;
  return { hx0, hx1, x0, x1, xc: (x0 + x1) / 2, z0: -14.8, z1: -0.2, gz1: -8.6, oy: 2.78, tx: hx0 + 4.3, sx: x0 + 0.55, dx: hx1 - 3.75, dz: -14.8 + 0.55 };
};

// ------------------------------------------------------------ stilisierte Figur (gesichtslos, Architekturmodell-Stil)
class Fig {
  constructor(parent, shirt, pants = 0x2b3038, skin = 0xd8cfc4) {
    const ms = mat(shirt, 0.85), mp = mat(pants, 0.9), mk = mat(skin, 0.7), msh = mat(0x1d1f23, 0.6);
    const cap = (r, l, m) => { const o = new T.Mesh(new T.CapsuleGeometry(r, l, 6, 14), m); o.castShadow = true; o.receiveShadow = true; return o; };
    const P = () => new T.Group();
    this.root = P(); parent.add(this.root);
    this.hips = P(); this.hips.position.y = 0.95; this.root.add(this.hips);
    const pel = cap(0.15, 0.06, mp); pel.scale.set(1.15, 1, 0.8); pel.position.y = 0.02; this.hips.add(pel);
    this.torso = P(); this.hips.add(this.torso);
    const ch = cap(0.165, 0.3, ms); ch.scale.set(1.12, 1, 0.78); ch.position.y = 0.3; this.torso.add(ch);
    const neck = cap(0.05, 0.05, mk); neck.position.y = 0.58; this.torso.add(neck);
    this.head = new T.Mesh(new T.SphereGeometry(0.105, 24, 18), mk); this.head.scale.set(0.92, 1.12, 1); this.head.position.y = 0.73; this.head.castShadow = true; this.torso.add(this.head);
    this.arm = []; this.elb = []; this.leg = []; this.knee = [];
    for (const sx of [-1, 1]) {
      const sh = P(); sh.position.set(sx * 0.215, 0.52, 0); this.torso.add(sh);
      const ua = cap(0.052, 0.2, ms); ua.position.y = -0.14; sh.add(ua);
      const el = P(); el.position.y = -0.29; sh.add(el);
      const fa = cap(0.045, 0.19, mk); fa.position.y = -0.13; el.add(fa);
      const hd = new T.Mesh(new T.SphereGeometry(0.048, 12, 10), mk); hd.position.y = -0.27; el.add(hd);
      this.arm.push(sh); this.elb.push(el);
      const hp = P(); hp.position.set(sx * 0.095, 0, 0); this.hips.add(hp);
      const th = cap(0.075, 0.3, mp); th.position.y = -0.22; hp.add(th);
      const kn = P(); kn.position.y = -0.45; hp.add(kn);
      const sn = cap(0.06, 0.32, mp); sn.position.y = -0.2; kn.add(sn);
      const ft = new T.Mesh(new T.BoxGeometry(0.1, 0.06, 0.24), msh); ft.position.set(0, -0.44, 0.05); ft.castShadow = true; kn.add(ft);
      this.leg.push(hp); this.knee.push(kn);
    }
    this.box = new T.Group(); this.hips.add(this.box); this.box.position.set(0, 0.28, 0.34); this.box.visible = false;
    bx(this.box, 0.42, 0.3, 0.34, mat(0xb8875a, 0.85), 0, 0, 0); bx(this.box, 0.43, 0.04, 0.08, mat(0xd9c39a, 0.5), 0, 0.15, 0);
    this.pose({});
  }
  // p: {x, y, z, ry, walk (Phase in Schritten), carry, sit, lie, work, reach, type, lean, hide}
  pose(p) {
    const r = this.root; r.visible = !p.hide; if (p.hide) return;
    r.position.set(p.x ?? 0, p.y ?? 0.04, p.z ?? 0); r.rotation.set(0, p.ry ?? 0, 0);
    const z = (o) => o.rotation.set(0, 0, 0);
    [this.hips, this.torso, ...this.arm, ...this.elb, ...this.leg, ...this.knee].forEach(z);
    this.hips.position.set(0, 0.95, 0); this.head.rotation.set(0, 0, 0); this.box.visible = !!p.carry;
    this.arm[0].rotation.z = 0.06; this.arm[1].rotation.z = -0.06;
    if (p.walk !== undefined) {
      const ph = p.walk * Math.PI, s = Math.sin(ph), c = Math.cos(ph);
      this.leg[0].rotation.x = 0.42 * s; this.leg[1].rotation.x = -0.42 * s;
      this.knee[0].rotation.x = 0.55 * Math.max(0, -c); this.knee[1].rotation.x = 0.55 * Math.max(0, c);
      this.hips.position.y = 0.95 - 0.025 * Math.abs(s) + 0.012;
      if (!p.carry) { this.arm[0].rotation.x = -0.32 * s; this.arm[1].rotation.x = 0.32 * s; this.elb[0].rotation.x = -0.25; this.elb[1].rotation.x = -0.25; }
      this.torso.rotation.y = 0.06 * s;
    }
    if (p.carry) for (let i = 0; i < 2; i++) { this.arm[i].rotation.x = -0.75; this.elb[i].rotation.x = -0.75; this.arm[i].rotation.z = i ? -0.18 : 0.18; }
    if (p.sit) {
      this.hips.position.y = 0.52; this.hips.position.z = -0.05;
      for (let i = 0; i < 2; i++) { this.leg[i].rotation.x = -1.5; this.knee[i].rotation.x = 1.45; this.leg[i].rotation.z = (i ? -1 : 1) * 0.06; }
      this.torso.rotation.x = 0.05;
      if (p.type !== undefined) { const tp = p.type; for (let i = 0; i < 2; i++) { this.arm[i].rotation.x = -0.55; this.elb[i].rotation.x = -1.05 + 0.08 * Math.sin(tp * 9 + i * 2); this.arm[i].rotation.z = i ? -0.25 : 0.25; } }
    }
    if (p.lie) { // Rückenlage, Kopf Richtung -z der Figur (Füße +z)
      this.hips.position.set(0, 0.12, 0); this.hips.rotation.x = Math.PI / 2;
      for (let i = 0; i < 2; i++) { this.arm[i].rotation.z = i ? -0.18 : 0.18; this.leg[i].rotation.x = 0; }
      this.knee[1].rotation.x = p.lie > 1 ? 0.6 : 0; this.leg[1].rotation.x = p.lie > 1 ? -0.6 * (0.5 + 0.5 * Math.sin(p.lie)) : 0;
    }
    if (p.work !== undefined) { // Therapeut: vorgebeugt, Hände nach vorn unten
      this.torso.rotation.x = 0.42; const w = Math.sin(p.work * 2.4) * 0.12;
      for (let i = 0; i < 2; i++) { this.arm[i].rotation.x = -0.75 + (i ? w : -w); this.elb[i].rotation.x = -0.35; this.arm[i].rotation.z = i ? -0.22 : 0.22; }
      this.leg[0].rotation.x = -0.12; this.leg[1].rotation.x = 0.18; this.knee[0].rotation.x = 0.12;
    }
    if (p.reach) { for (let i = 0; i < 2; i++) { this.arm[i].rotation.x = -p.reach * 1.9; this.elb[i].rotation.x = -0.3; } }
    if (p.lean) this.torso.rotation.x = p.lean;
    if (p.look) this.head.rotation.y = p.look;
  }
}
const lerp = (a, b, k) => a + (b - a) * k, cl = k => Math.min(1, Math.max(0, k)), sm = k => { k = cl(k); return k * k * (3 - 2 * k); };
// Weg: Punkte [[x,z],...], Geschwindigkeit ~1.25 m/s, liefert Position + Blickrichtung + Schrittphase
export function along(pts, d) {
  let acc = 0;
  for (let i = 0; i < pts.length - 1; i++) {
    const [ax, az] = pts[i], [bx_, bz] = pts[i + 1], L = Math.hypot(bx_ - ax, bz - az);
    if (d <= acc + L || i === pts.length - 2) { const k = cl((d - acc) / L); return { x: lerp(ax, bx_, k), z: lerp(az, bz, k), ry: Math.atan2(bx_ - ax, bz - az), walk: d / 0.72, end: d >= acc + L && i === pts.length - 2 }; }
    acc += L;
  }
}

// ------------------------------------------------------------ Aufbau
export function build(ctx) {
  C = ctx; T = ctx.THREE; S = ctx.scene; Mx = ctx.M;
  const groups = {};
  for (const n of [2, 3, 5]) { const g = new T.Group(); S.add(g); groups[n] = g; H.unit[n] = ctx.buildInterior(n, g); }
  H.unit[4] = unitGeo(4);
  physio(groups[3], unitGeo(3)); elektro(groups[5], unitGeo(5)); buero2(groups[2], unitGeo(2));
  // Figuren
  const F = H.fig;
  F.lager = new Fig(S, 0x2f5d8a); F.buero4 = new Fig(S, 0xe9e4dc, 0x3b4250); F.buero4b = new Fig(S, 0x7d8f74);
  F.ther = new Fig(S, 0xf4f4f2, 0x30566b); F.pat = new Fig(S, 0x9a6b4c, 0x3a3f47); F.empf = new Fig(S, 0x5f7a8a);
  F.el = new Fig(S, 0xe0661b, 0x2a3440); F.eloff = new Fig(S, 0x33475b);
  F.buero2 = new Fig(S, 0xdad3c8, 0x2e3440); F.buero2b = new Fig(S, 0x8a5a44); F.kurier = new Fig(S, 0x2f6f8f, 0x26323c); F.lager2 = new Fig(S, 0x56626e);
  // Fahrzeuge
  H.van.el = ctx.film2Van('elektro', false); H.van.paket = ctx.film2Van('paket', false);
  H.van.main = ctx.F2.van;
  F.kunde = new Fig(S, 0x8c2f39, 0x2b2f36);
  // Kundenauto (Kombi, dunkelblau-metallic), Front in +z
  const car = new T.Group(); S.add(car); H.car = car; car.visible = false;
  const paint = mat(0x24344d, 0.3, 0.6), glass = mat(0x0c1118, 0.08, 0.3), dark = mat(0x16181c, 0.7), tyre = mat(0x111111, 0.85), rim = mat(0xaab0b6, 0.3, 0.8);
  bx(car, 1.82, 0.62, 4.6, paint, 0, 0.62, 0); const hood = bx(car, 1.78, 0.12, 1.1, paint, 0, 0.96, 1.6); hood.rotation.x = 0.08;
  bx(car, 1.68, 0.56, 2.5, paint, 0, 1.2, -0.45); bx(car, 1.7, 0.46, 2.3, glass, 0, 1.2, -0.45);
  const ws = bx(car, 1.62, 0.05, 0.75, glass, 0, 1.2, 1.0); ws.rotation.x = 0.62;
  bx(car, 1.7, 0.05, 2.1, paint, 0, 1.49, -0.5);
  for (const sx of [-1, 1]) { bx(car, 0.34, 0.1, 0.04, new T.MeshStandardMaterial({ color: 0xffffff, emissive: 0xfff4e0, emissiveIntensity: 2 }), sx * 0.62, 0.82, 2.3); bx(car, 0.3, 0.1, 0.04, new T.MeshStandardMaterial({ color: 0x400000, emissive: 0xff2010, emissiveIntensity: 1.5 }), sx * 0.66, 0.84, -2.3); }
  bx(car, 1.86, 0.2, 0.12, dark, 0, 0.36, 2.3); bx(car, 1.86, 0.2, 0.12, dark, 0, 0.36, -2.3);
  for (const sx of [-1, 1]) for (const z of [1.45, -1.45]) { const w = new T.Mesh(new T.CylinderGeometry(0.33, 0.33, 0.24, 26), tyre); w.rotation.z = Math.PI / 2; w.position.set(sx * 0.82, 0.33, z); w.castShadow = true; car.add(w); const r = new T.Mesh(new T.CylinderGeometry(0.2, 0.2, 0.25, 18), rim); r.rotation.z = Math.PI / 2; r.position.copy(w.position); car.add(r); }
  car.traverse(o => { if (o.isMesh) o.castShadow = true; });
  // Vordertür Einheit 2 öffnet sich: Original-Türblatt + Glas + Griff ausblenden, eigenes drehbares Türblatt
  const hidden = []; const near = (o, x, y) => Math.abs(o.position.x - x) < 0.03 && Math.abs(o.position.y - y) < 0.03 && o.position.z > -15.06 && o.position.z < -14.9;
  S.children.forEach(o => { if (o.isMesh && (near(o, 40.172, 1.09) || near(o, 40.172, 1.475) || near(o, 40.522, 1.25))) hidden.push(o); });
  H.doorHidden = hidden;
  const dp = new T.Group(); dp.position.set(39.692, 0, -14.925); S.add(dp); H.door2 = dp; dp.visible = false;
  bx(dp, 0.96, 2.18, 0.05, Mx.frame, 0.48, 1.09, 0); bx(dp, 0.52, 0.95, 0.056, Mx.glass, 0.48, 1.475, 0); bx(dp, 0.034, 0.9, 0.07, Mx.inox, 0.83, 1.25, -0.06);
  // beleuchtete Fenster aller übrigen Einheiten (Abend-Finale), Stärke je Bild über s.litW(k)
  H.litMat = new T.MeshStandardMaterial({ color: 0xffe0b0, emissive: 0xffc27a, emissiveIntensity: 0, transparent: true, opacity: 0, roughness: 0.1 });
  H.lit = new T.Group(); S.add(H.lit); const UWd = 48.5 / 7, zf = -15 - 0.07;
  const pane = (xa, xb, ya, yb) => { const p = new T.Mesh(new T.PlaneGeometry(xb - xa - 0.13, yb - ya - 0.13), H.litMat); p.position.set((xa + xb) / 2, (ya + yb) / 2, zf); p.rotation.y = Math.PI; H.lit.add(p); };
  for (let n = 1; n <= 7; n++) { if (n === 4) continue; const u0 = (n - 1) * UWd, wood = 2.75; pane(48.5 - (u0 + 5.75), 48.5 - (u0 + 1.75), 4.15, 5.2); pane(48.5 - (u0 + wood + 3.05), 48.5 - (u0 + wood + 0.55), 0.95, 2.25); }
}

function physio(g, u) {
  const { x0, x1, xc, z0, gz1, oy } = u;
  const mWood = mat(0xc9a77c, 0.55), mBench = mat(0x2f6e73, 0.6), mWhite = mat(0xf5f4f1, 0.5), mBall = mat(0x3f8fc0, 0.35), mMat = mat(0x5d7f6b, 0.95), mMirror = mat(0xdfe8ee, 0.05, 0.9), mGreen = Mx.leaf;
  // heller Holzboden in der ganzen Einheit
  const fl = new T.Mesh(new T.PlaneGeometry(x1 - x0, -0.4 - z0), mWood); fl.rotation.x = -Math.PI / 2; fl.position.set(xc, 0.05, (z0 - 0.4) / 2); fl.receiveShadow = true; g.add(fl);
  // zwei Behandlungsliegen (längs), Raumteiler dazwischen
  const bench = (x, z) => { bx(g, 0.7, 0.12, 1.95, mBench, x, 0.72, z); bx(g, 0.62, 0.62, 1.6, mWhite, x, 0.36, z); bx(g, 0.5, 0.06, 0.35, mWhite, x, 0.81, z - 0.75); };
  bench(xc + 1.6, -5.2); bench(xc + 1.6, -1.9);
  bx(g, 2.2, 1.9, 0.06, mat(0xe9ecef, 0.4), xc + 2.15, 0.95, -3.55); bx(g, 2.2, 0.05, 0.08, mat(0x8a8f96, 0.4, 0.5), xc + 2.15, 1.92, -3.55);
  // Sprossenwand + Spiegel an der Wand x1 unter/neben der Galerie, Gymnastikball, Matten
  for (let i = 0; i < 2; i++) { const zz = -8.0 + i * 0.95; bx(g, 0.06, 2.4, 0.06, mWood, x1 - 0.06, 1.2, zz - 0.42); bx(g, 0.06, 2.4, 0.06, mWood, x1 - 0.06, 1.2, zz + 0.42); for (let k = 0; k < 13; k++) { const r = new T.Mesh(new T.CylinderGeometry(0.018, 0.018, 0.84, 10), mWood); r.rotation.x = Math.PI / 2; r.position.set(x1 - 0.06, 0.2 + k * 0.17, zz); g.add(r); } }
  bx(g, 0.02, 1.8, 2.4, mMirror, x0 + 0.02, 1.25, -2.4); bx(g, 0.03, 1.86, 2.46, mat(0x8a8f96, 0.4, 0.5), x0 + 0.01, 1.25, -2.4);
  const ball = new T.Mesh(new T.SphereGeometry(0.33, 32, 24), mBall); ball.position.set(x0 + 1.0, 0.38, -1.4); ball.castShadow = true; g.add(ball);
  for (let i = 0; i < 2; i++) bx(g, 0.62, 0.02, 1.8, mMat, x0 + 1.9 + i * 0.75, 0.065, -2.6);
  // Hanteln / Theraband-Ständer
  for (let i = 0; i < 4; i++) cy(g, 0.05, 0.05, 0.28, mat([0xe0661b, 0x3f8fc0, 0x7d8f74, 0x30363e][i], 0.5), x0 + 0.35, 0.95 + i * 0.22, -5.4, 16).rotation.z = Math.PI / 2;
  bx(g, 0.4, 1.8, 0.3, mWood, x0 + 0.35, 0.9, -5.4);
  // Empfang + Wartebereich unter der Galerie
  bx(g, 1.8, 1.05, 0.55, mWhite, xc + 1.2, 0.53, -11.6); bx(g, 1.85, 0.04, 0.6, mWood, xc + 1.2, 1.07, -11.6);
  bx(g, 1.6, 0.42, 0.7, mat(0x56626e, 0.95), x0 + 1.6, 0.21 + 0.05, -13.9); bx(g, 1.6, 0.45, 0.16, mat(0x56626e, 0.95), x0 + 1.6, 0.5, -14.25);
  for (const [px, pz] of [[x1 - 0.5, -14.3], [x0 + 0.5, -9.2], [x1 - 0.45, -0.9]]) { cy(g, 0.22, 0.17, 0.5, mWhite, px, 0.3, pz); const pl = new T.Mesh(new T.IcosahedronGeometry(0.5, 2), mGreen); pl.position.set(px, 1.0, pz); pl.scale.set(1, 1.35, 1); pl.castShadow = true; g.add(pl); }
  // warme Pendelleuchten über den Liegen
  const lm = new T.MeshStandardMaterial({ color: 0xffffff, emissive: 0xffe2b8, emissiveIntensity: 2.2 });
  for (const z of [-5.2, -1.9]) { bx(g, 0.01, 3.4, 0.01, Mx.black, xc + 1.6, 4.7, z, false); const sh = cy(g, 0.25, 0.32, 0.22, mat(0x2a2f36, 0.5), xc + 1.6, 2.95, z); const b = new T.Mesh(new T.CircleGeometry(0.24, 24), lm); b.rotation.x = Math.PI / 2; b.position.set(xc + 1.6, 2.83, z); g.add(b); }
  const pl = new T.PointLight(0xffe2c0, 18, 9, 1.6); pl.position.set(xc + 1.6, 2.6, -3.5); g.add(pl);
}

function elektro(g, u) {
  const { x0, x1, xc, z0, gz1 } = u;
  const mDrum = mat(0x9c7350, 0.85), mDrum2 = mat(0x6f8c5a, 0.85), mCable = [mat(0x1d1f23, 0.6), mat(0xe8e6e1, 0.6), mat(0xd0661b, 0.6), mat(0x2f5d8a, 0.6)];
  const mRack = mat(0x1f4e9c, 0.45, 0.4), mPipe = mat(0x9ea3a8, 0.45, 0.1), mPipeO = mat(0xe0661b, 0.5), mBench = mat(0x3a4250, 0.6), mTop = Mx.plank;
  // Kabeltrommel-Regal an der Wand x1 (Achsen quer), Trommeln drehbar
  const drum = (x, y, z, r, w, m, mc) => { const gg = new T.Group(); gg.position.set(x, y, z); g.add(gg);
    for (const s of [-1, 1]) { const d = new T.Mesh(new T.CylinderGeometry(r, r, 0.04, 32), m); d.rotation.z = Math.PI / 2; d.position.x = s * w / 2; d.castShadow = true; gg.add(d); }
    const c = new T.Mesh(new T.CylinderGeometry(r * 0.78, r * 0.78, w - 0.04, 28), mc); c.rotation.z = Math.PI / 2; c.castShadow = true; gg.add(c); return gg; };
  for (const z of [-1.3, -3.9]) { for (const dz of [-1.2, 1.2]) bx(g, 0.08, 2.6, 0.08, mRack, x1 - 0.45, 1.3, z + dz); for (const y of [0.55, 1.55, 2.5]) { bx(g, 0.9, 0.06, 0.06, mRack, x1 - 0.45, y, z - 1.2); bx(g, 0.9, 0.06, 0.06, mRack, x1 - 0.45, y, z + 1.2); const ax = new T.Mesh(new T.CylinderGeometry(0.025, 0.025, 2.5, 10), mPipe); ax.rotation.x = Math.PI / 2; ax.position.set(x1 - 0.45, y + 0.1, z); g.add(ax); } }
  let k = 0; for (const z of [-1.3, -3.9]) for (const y of [0.55, 1.55]) for (const dz of [-0.75, 0, 0.75]) { const dd = drum(x1 - 0.45, y + 0.1 + 0.32 * 0 + 0.0, z + dz, 0.32, 0.55, k % 3 ? mDrum : mDrum2, mCable[k % 4]); dd.rotation.y = Math.PI / 2; k++; }
  // Trommeln am Boden + Großtrommel
  H.drumFloor = drum(xc - 0.9, 0.5, -1.2, 0.46, 0.5, mDrum, mCable[0]);
  drum(xc - 2.0, 0.4, -0.9, 0.36, 0.45, mDrum2, mCable[2]).rotation.y = 0.4;
  // Kragarmregal mit Installationsrohren an der Wand x0 (hinter der Stiege bis zum Tor)
  for (const z of [-3.8, -2.2, -0.9]) { bx(g, 0.08, 2.6, 0.08, mRack, x0 + 0.06, 1.3, z); for (const y of [0.5, 1.1, 1.7, 2.3]) bx(g, 0.55, 0.05, 0.05, mRack, x0 + 0.33, y, z); }
  for (const y of [0.5, 1.1, 1.7, 2.3]) for (let i = 0; i < 9; i++) { const p = new T.Mesh(new T.CylinderGeometry(0.03, 0.03, 3.6, 10), (y === 1.1 || (i % 4 === 0)) ? mPipeO : mPipe); p.rotation.x = Math.PI / 2; p.position.set(x0 + 0.12 + i * 0.05, y + 0.06 + (i % 2) * 0.05, -2.35); p.castShadow = true; g.add(p); }
  // Werkbank + Lochwand unter der Galerie (Wand x1), Kleinteilekästen
  bx(g, 0.75, 0.05, 2.4, mTop, x1 - 0.42, 0.92, -10.2); bx(g, 0.7, 0.85, 2.3, mBench, x1 - 0.42, 0.45, -10.2);
  bx(g, 0.03, 1.1, 2.4, mat(0x9aa1a8, 0.5, 0.4), x1 - 0.03, 1.65, -10.2);
  for (let i = 0; i < 10; i++) bx(g, 0.04, 0.22, 0.05, mCable[i % 4], x1 - 0.06, 1.4 + (i % 3) * 0.3, -11.2 + i * 0.22);
  for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) bx(g, 0.35, 0.18, 0.28, [mat(0x2f5d8a, 0.5), mat(0xe0661b, 0.5), mat(0xf2b31b, 0.5)][(r + c) % 3], x0 + 0.25, 0.2 + r * 0.32, -13.9 + c * 0.32);
  bx(g, 0.5, 1.4, 2.1, mat(0x8c9096, 0.4, 0.3), x0 + 0.27, 0.7, -12.95).material.transparent = false;
  // Schaltschrank-Musteraufbau
  bx(g, 0.8, 1.6, 0.3, mat(0xe8e9ea, 0.4), xc + 0.4, 0.85, -14.45); bx(g, 0.7, 0.02, 0.02, mCable[2], xc + 0.4, 1.2, -14.29); bx(g, 0.7, 0.02, 0.02, mCable[0], xc + 0.4, 0.9, -14.29);
}

function buero2(g, u) {
  const { x0, x1, xc, z0, gz1 } = u, gy = 2.58;
  const mGlass = new T.MeshStandardMaterial({ color: 0xdfeaf2, roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.22 }), mFrame = mat(0x23262b, 0.5, 0.4), mWood = Mx.plank, mDoor = mat(0xb08a62, 0.55);
  const mWhite = mat(0xf5f4f1, 0.5), mScr = new T.MeshStandardMaterial({ color: 0x0b1220, emissive: 0x9ab8e0, emissiveIntensity: 0.6, roughness: 0.2 }), mFab = mat(0x30363e, 0.92), mRack = mat(0x1f4e9c, 0.45, 0.4), mOr = mat(0xe0661b, 0.45, 0.3);
  // Glas-Trennwand unter der Galerie-Kante mit Holztür (Büro unten beim Eingang)
  const zw = gz1 - 0.05; const doorX = x1 - 2.1;
  bx(g, x1 - x0, 0.08, 0.1, mFrame, xc, gy - 0.04, zw);
  for (let x = x0 + 1.15; x < x1; x += 1.1) { if (Math.abs(x - doorX) < 0.55) continue; bx(g, 0.06, gy, 0.08, mFrame, x, gy / 2, zw); }
  const pane = (xa, xb) => { const p = new T.Mesh(new T.PlaneGeometry(xb - xa, gy - 0.1), mGlass); p.position.set((xa + xb) / 2, gy / 2, zw); g.add(p); };
  pane(x0 + 0.05, doorX - 0.5); pane(doorX + 0.5, x1 - 0.02);
  bx(g, 0.08, gy, 0.1, mFrame, doorX - 0.5, gy / 2, zw); bx(g, 0.08, gy, 0.1, mFrame, doorX + 0.5, gy / 2, zw); bx(g, 1.0, gy - 2.15, 0.1, mWhite, doorX, 2.15 + (gy - 2.15) / 2, zw);
  const door = bx(g, 0.92, 2.1, 0.05, mDoor, doorX, 1.06, zw); bx(g, 0.03, 0.03, 0.16, Mx.inox, doorX - 0.36, 1.05, zw + 0.06);
  // Folienstreifen auf Glas
  bx(g, x1 - x0 - 0.2, 0.08, 0.005, mat(0xffffff, 0.6), xc, 1.4, zw + 0.012, false);
  // Büro unten: 2 Arbeitsplätze, Besprechungstisch, Pflanze
  for (const [cx, cz] of [[xc - 1.3, -13.6], [xc + 0.6, -13.6]]) {
    bx(g, 1.4, 0.03, 0.75, mWood, cx, 0.74, cz); for (const s of [-1, 1]) bx(g, 0.05, 0.72, 0.65, Mx.black, cx + s * 0.65, 0.36, cz);
    bx(g, 0.58, 0.34, 0.025, mScr, cx, 1.1, cz - 0.2); bx(g, 0.6, 0.36, 0.02, Mx.black, cx, 1.1, cz - 0.215); bx(g, 0.05, 0.16, 0.05, Mx.black, cx, 0.84, cz - 0.23);
    bx(g, 0.44, 0.015, 0.14, Mx.steel, cx, 0.763, cz + 0.1);
    bx(g, 0.5, 0.07, 0.48, mFab, cx, 0.48, cz + 0.62); bx(g, 0.46, 0.55, 0.06, mFab, cx, 0.8, cz + 0.88); cy(g, 0.04, 0.04, 0.4, Mx.black, cx, 0.24, cz + 0.62, 10);
  }
  cy(g, 0.5, 0.5, 0.03, mWood, xc + 0.3, 0.74, -10.6, 40); cy(g, 0.04, 0.04, 0.72, Mx.black, xc + 0.3, 0.37, -10.6, 10);
  for (const a of [0, 2.1, 4.2]) { const cx = xc + 0.3 + Math.sin(a) * 0.68, cz = -10.6 + Math.cos(a) * 0.68; const cg = new T.Group(); cg.position.set(cx, 0, cz); cg.rotation.y = a; g.add(cg); bx(cg, 0.46, 0.06, 0.46, mFab, 0, 0.47, 0); bx(cg, 0.44, 0.42, 0.05, mFab, 0, 0.72, 0.21); for (const [lx, lz] of [[-0.19, -0.19], [0.19, -0.19], [-0.19, 0.19], [0.19, 0.19]]) bx(cg, 0.03, 0.45, 0.03, Mx.black, lx, 0.22, lz); }
  bx(g, 0.45, 2.0, 2.4, mWhite, x0 + 0.24, 1.0, -12.2);
  cy(g, 0.22, 0.17, 0.5, mWhite, x1 - 0.5, 0.3, -14.3); const pl = new T.Mesh(new T.IcosahedronGeometry(0.5, 2), Mx.leaf); pl.position.set(x1 - 0.5, 1.0, -14.3); pl.scale.set(1, 1.35, 1); g.add(pl);
  const ol = new T.PointLight(0xffe2c0, 10, 7, 1.6); ol.position.set(xc, 2.3, -11.6); g.add(ol);
  // Lager hinten: Palettenregal an der Wand x1, Paletten mit Paketen beim Tor
  for (const z of [-7.6, -4.9, -2.2]) { for (const dz of [-1.3, 1.3]) { bx(g, 0.08, 4.2, 0.08, mRack, x1 - 1.05, 2.1, z + dz); bx(g, 0.08, 4.2, 0.08, mRack, x1 - 0.05, 2.1, z + dz); } for (const y of [1.6, 3.1]) { bx(g, 0.06, 0.12, 2.6, mOr, x1 - 1.05, y, z); bx(g, 0.06, 0.12, 2.6, mOr, x1 - 0.05, y, z); } }
  const card = [mat(0xb8875a, 0.85), mat(0xa87a4f, 0.85), mat(0xc9a07a, 0.85)];
  for (const z of [-7.6, -4.9, -2.2]) for (const y of [0.05, 1.66, 3.16]) { bx(g, 0.9, 0.14, 1.1, mat(0xc9a678, 0.85), x1 - 0.55, y + 0.07, z - 0.6); bx(g, 0.9, 0.14, 1.1, mat(0xc9a678, 0.85), x1 - 0.55, y + 0.07, z + 0.6);
    for (let i = 0; i < 6; i++) bx(g, 0.4, 0.32, 0.5, card[i % 3], x1 - 0.78 + (i % 2) * 0.45, y + 0.3 + Math.floor(i / 4) * 0.33, z - 0.6 + Math.floor((i % 4) / 2) * 1.2 - (i % 4 >= 2 ? 0 : 0)); }
  // Annahmepalette beim Tor (hier legt der Paketdienst ab)
  bx(g, 1.2, 0.14, 0.8, mat(0xc9a678, 0.85), xc - 1.4, 0.11, -2.6);
  H.recv = []; for (let i = 0; i < 5; i++) { const b = bx(g, 0.42, 0.3, 0.34, card[i % 3], xc - 1.65 + (i % 2) * 0.48, 0.34 + Math.floor(i / 2) * 0.31, -2.6 + (i % 2 ? 0.1 : -0.12)); H.recv.push(b); }
  // Hubwagen
  bx(g, 0.5, 0.08, 1.1, mOr, xc - 2.6, 0.1, -4.8); bx(g, 0.06, 1.0, 0.06, Mx.black, xc - 2.6, 0.6, -5.4);
}

// ------------------------------------------------------------ Zustand je Bild: Standard-Szene, Einstellungen überschreiben über s.act(lt, k, H)
export function update(t, s, lt, k) {
  const F = H.fig, u4 = H.unit[4], u3 = unitGeo(3), u5 = unitGeo(5), u2 = unitGeo(2);
  const tt = t; // Leerlauf-Bewegungen nach Video-Zeit
  // Handel (4): Lagerist steht am Regal, zwei Personen im Büro an der Insel
  F.lager.pose({ x: 26.0, z: -3.4, ry: Math.PI / 2, reach: 0.35 });
  F.buero4.pose({ x: 24.65, y: u4.oy, z: -13.3, ry: -Math.PI / 2, sit: 1, type: tt });
  F.buero4b.pose({ x: 22.15, y: u4.oy, z: -11.9, ry: Math.PI / 2, sit: 1, type: tt + 1 });
  // Physio (3)
  F.pat.pose({ x: u3.xc + 1.6, y: 0.78, z: -5.15, ry: Math.PI, lie: 2 + tt * 1.3 });
  F.ther.pose({ x: u3.xc + 0.95, z: -4.85, ry: Math.PI / 2, work: tt });
  F.empf.pose({ x: u3.xc + 1.2, z: -12.1, ry: Math.PI, sit: 1, type: tt });
  // Elektriker (5)
  F.el.pose({ x: u5.xc - 0.2, z: -1.9, ry: -0.6 });
  F.eloff.pose({ x: u5.dx + 0.15, y: u5.oy, z: u5.dz + 0.68, ry: Math.PI, sit: 1, type: tt });
  // Büro unten/oben (2)
  F.buero2.pose({ x: u2.xc - 1.3, z: -13.0, ry: Math.PI, sit: 1, type: tt });
  F.buero2b.pose({ x: u2.dx + 0.15, y: u2.oy, z: u2.dz + 0.68, ry: Math.PI, sit: 1, type: tt + 2 });
  F.kurier.pose({ hide: true }); F.lager2.pose({ x: u2.xc + 0.6, z: -3.6, ry: -0.9 });
  // Fahrzeuge + Tore
  H.van.el.visible = true; H.van.el.position.set(u5.tx, 0.04, -8.3); H.van.el.rotation.y = 0;
  H.van.paket.visible = false;
  for (const n of [2, 3, 5]) C.B1.tors[n].set(0);
  if (H.recv) H.recv.forEach((b, i) => b.visible = i < 3);
  H.car.visible = false; F.kunde.pose({ hide: true }); H.door2.visible = false; H.doorHidden.forEach(o => o.visible = true);
  const lw = s.litW ? s.litW(k) : 0; H.lit.visible = lw > 0; H.litMat.emissiveIntensity = 0.6 * lw; H.litMat.opacity = 0.65 * lw;
  if (s.act) s.act(lt, k, H, { Fig, along, sm, cl, lerp, u2, u3, u4, u5, door2 });
}
