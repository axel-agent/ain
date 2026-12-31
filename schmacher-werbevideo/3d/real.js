// Realistischer Look (?real=1): Alpen-Panorama + HDR-Licht (Poly Haven „alps_field“, CC0), fotografierte Oberflächen (Poly Haven, CC0), Bäume mit ez-tree (MIT)
import { EXRLoader } from 'three/addons/loaders/EXRLoader.js';
import { Tree } from './node_modules/@dgreenheck/ez-tree/build/ez-tree.es.js';
import { Reflector } from 'three/addons/objects/Reflector.js';
let sphere, mirror, C = null, kn = 0, shadowKey = null;
export const SUN_AZ = 113.6, SUN_EL = 42.3; // Sonnenstand passend zum gedrehten Panorama
const NOISE = `
float rh(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
float rn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(rh(i),rh(i+vec2(1,0)),f.x), mix(rh(i+vec2(0,1)),rh(i+vec2(1,1)),f.x), f.y); }
float rf(vec2 p){ return rn(p)*.5+rn(p*2.1+7.)*.27+rn(p*4.3+3.)*.15+rn(p*9.1)*.08; }`;
// Bodenmaterial: Weltkoordinaten statt UV, zwei verdrehte Maßstäbe gegen Kachelmuster, großflächige Farbschwankung
function ground(mat, code, uniforms = {}) {
  mat.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, uniforms);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <project_vertex>', '#include <project_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;\n' + Object.keys(uniforms).map(k => `uniform sampler2D ${k};`).join('\n') + NOISE).replace('#include <map_fragment>', `vec2 w = vWP.xz; mat2 R = mat2(.82,.57,-.57,.82); float dist = length(vWP - cameraPosition);\n${code}`);
  };
  const key = 'real' + (kn++); mat.customProgramCacheKey = () => key; mat.needsUpdate = true;
}
// beidseitige Blätter ohne umgedrehte Normale (sonst sind Rückseiten schwarz), etwas Durchleuchtung
function leafy(mat, glow = .10) { mat.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <normal_fragment_begin>', 'vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal; float faceDirection = 1.;').replace('#include <emissivemap_fragment>', `totalEmissiveRadiance += diffuseColor.rgb * ${glow.toFixed(2)};`); }; mat.customProgramCacheKey = () => 'leafy' + glow; return mat; }
export async function build(ctx) {
  C = ctx; const { THREE, scene, M, trees, hedges, sky, pmrem, tex, setRep, MAXANISO } = ctx;
  const TL = new THREE.TextureLoader();
  const T = async (f, srgb = true) => { const t = await TL.loadAsync('real/' + f); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = MAXANISO; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
  const [pano, grass, asph, grav, pave, exr] = await Promise.all([T('alps_8k.jpg'), T('grass_foto.jpg'), T('clean_asphalt_diff.jpg'), T('gravel_floor_02_diff.jpg'), T('rectangular_paving_diff.jpg'), new EXRLoader().loadAsync('real/alps_1k.exr')]);
  // Himmel: Kugel, die der Kamera folgt (Horizont im Unendlichen)
  const az = THREE.MathUtils.degToRad(SUN_AZ), want = Math.atan2(Math.cos(az), Math.sin(az)), have = Math.atan2(0.588, 0.809), rot = have - want;
  sky.visible = false; pano.repeat.x = -1; pano.offset.x = 1; pano.generateMipmaps = false; pano.minFilter = THREE.LinearFilter;
  sphere = new THREE.Mesh(new THREE.SphereGeometry(11000, 96, 64), new THREE.MeshBasicMaterial({ map: pano, side: THREE.BackSide, fog: false, depthWrite: false })); sphere.rotation.y = rot; sphere.renderOrder = -10; sphere.frustumCulled = false; scene.add(sphere);
  sphere.material.color.setScalar(2.1);
  exr.mapping = THREE.EquirectangularReflectionMapping; scene.environment = pmrem.fromEquirectangular(exr).texture; scene.environmentRotation.y = Math.PI + rot; // an Sonne geeicht
  M.mountain.visible = false;
  // Flächen
  const U = t => ({ value: t });
  for (const m of [M.grass, M.fields, M.asphalt, M.gravel]) m.map = m.map; // map bleibt für USE_MAP aktiv
  const G = `vec3 g1 = texture2D(uG, w*.23).rgb, g2 = texture2D(uG, R*w*.071+.3).rgb; vec3 g = mix(g1, g2, smoothstep(12., 70., dist)*.75+.2);`;
  ground(M.grass, `${G} float n = rf(w*.11), n2 = rf(w*.6+9.); g *= mix(vec3(.80,.86,.70), vec3(1.10,1.06,.92), n) * (.86+.28*n2); float lum = dot(g, vec3(.3,.6,.1)); g = mix(vec3(lum), g, .85); diffuseColor.rgb = g * vec3(.70,.80,.52);`, { uG: U(grass) });
  ground(M.fields, `${G} vec3 f = texture2D(map, vMapUv).rgb; float n = rf(w*.018), n2 = rf(w*.16); float lum = dot(f, vec3(.3,.6,.1)); f = mix(vec3(lum)*vec3(1.04,1.02,.86), f, .62); float gl = dot(g, vec3(.3,.6,.1)) / .13; f *= mix(1., clamp(gl,.35,2.1), .8) * (.72+.56*n) * (.85+.3*n2); diffuseColor.rgb = f * vec3(.66,.63,.46);`, { uG: U(grass) });
  ground(M.asphalt, `vec3 a = mix(texture2D(uA, w*.31).rgb, texture2D(uA, R*w*.083).rgb, .45); float n = rf(w*.13), n2 = rf(w*1.3); float sp = rh(floor(w*70.)); a *= (.66+.68*n)*(.93+.14*n2); a *= 1. + (sp-.5)*.30*(1.-smoothstep(4.,16.,dist)); diffuseColor.rgb = a*vec3(.56,.56,.56);`, { uA: U(asph) });
  ground(M.gravel, `diffuseColor.rgb = texture2D(uV, w*1.1).rgb*.85;`, { uV: U(grav) });
  M.paver.map = pave; M.paver.color.set(0xd8d8d8); M.paver.needsUpdate = true;
  M.line.color.set(0xc9c9c4);
  // Nachbarhallen: Trapezblech statt glatter Quader
  const rib = document.createElement('canvas'); rib.width = 1024; rib.height = 256; const g2 = rib.getContext('2d'); g2.fillStyle = '#fff'; g2.fillRect(0, 0, 1024, 256);
  for (let i = 0; i < 128; i++) { g2.fillStyle = i % 2 ? 'rgba(0,0,0,.13)' : 'rgba(0,0,0,.03)'; g2.fillRect(i * 8, 0, 5, 256); } const gr = g2.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, 'rgba(0,0,0,.10)'); gr.addColorStop(.12, 'rgba(0,0,0,0)'); gr.addColorStop(.86, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(40,34,26,.35)'); g2.fillStyle = gr; g2.fillRect(0, 0, 1024, 256);
  const rt = new THREE.CanvasTexture(rib); rt.colorSpace = THREE.SRGBColorSpace; rt.anisotropy = MAXANISO; for (const m of [M.hall, M.hallDark]) { m.map = rt; m.needsUpdate = true; } M.hall.color.set(0xa9adaf); M.hallDark.color.set(0x5a6066);
  // Dach: matte Folie, fleckig
  ground(M.roof, `float n = rf(w*.35), n2 = rf(w*2.2); float s = smoothstep(.985,1.,abs(fract(w.x/1.5)*2.-1.)); diffuseColor.rgb = vec3(.062,.066,.072)*(.75+.45*n)*(.9+.2*n2)*(1.-.35*s);`); M.roof.metalness = 0; M.roof.roughness = .85;
  M.anth.metalness = .15; M.anth.color.set(0xd6dade); M.wood.color.set(0xc4c6c4); M.wood.metalness = 0; M.wood.roughness = .75; M.glass.color.set(0x5c6b7c);
  // Halle: helle Decke, geschliffener Betonboden mit echter Spiegelung
  if (M.ceil) { M.ceil.emissive.set(0xfff4e4); M.ceil.emissiveIntensity = .34; M.ceil.emissiveMap = M.ceil.map; }
  ground(M.hallFloor, `float n = rf(w*.55), n2 = rf(w*3.1), n3 = rh(floor(w*180.)); diffuseColor.rgb = vec3(.40,.395,.38)*(.78+.42*n)*(.93+.14*n2)*(.985+.03*n3); float jx = min(abs(w.y+5.), abs(w.y+10.)); diffuseColor.rgb *= 1.-.35*(1.-smoothstep(.004,.012,jx));`); M.hallFloor.roughness = .6; M.hallFloor.envMapIntensity = .25;
  { const w = C.heroX1 - C.heroX0 - .24, d = 14.6; mirror = new Reflector(new THREE.PlaneGeometry(w, d), { textureWidth: 540, textureHeight: 960, multisample: 0, clipBias: .002 }); mirror.rotation.x = -Math.PI / 2; mirror.position.set((C.heroX0 + C.heroX1) / 2, .043, -7.5);
    const m = mirror.material; m.transparent = true; m.depthWrite = false;
    m.vertexShader = `uniform mat4 textureMatrix; varying vec4 vUv; varying vec3 vP; void main(){ vUv = textureMatrix * vec4(position,1.); vP = (modelMatrix*vec4(position,1.)).xyz; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`;
    m.fragmentShader = `uniform vec3 color; uniform sampler2D tDiffuse; varying vec4 vUv; varying vec3 vP; ${NOISE}
      void main(){ vec2 u = vUv.xy/vUv.w; vec3 V = cameraPosition - vP; float D = length(V); float ca = max(V.y/D, 0.); float f = .07 + .75*pow(1.-ca, 4.); float b = .0035 + .004*rf(vP.xz*2.);
      vec3 s = vec3(0.); float W = 0.; for(int i=-3;i<=3;i++) for(int j=-3;j<=3;j++){ vec2 o = vec2(float(i),float(j)*1.8); float g = exp(-dot(o,o)*.12); s += g*min(texture2D(tDiffuse, u+o*b*.5).rgb, vec3(3.)); W += g; }
      gl_FragColor = vec4(s/W, f*(.75+.35*rf(vP.xz*.8))); }`;
    m.needsUpdate = true; C.interior.add(mirror); }
  for (const m of [M.panelWhite, M.ceil, M.hallFloor, M.glulam, M.plank]) { m.envMap = scene.environment; m.envMapRotation.y = scene.environmentRotation.y; m.envMapIntensity = .38; }
  // ---- Bäume
  const sp = [['Ash Medium', 3], ['Oak Medium', 11], ['Oak Small', 5], ['Ash Small', 21], ['Pine Medium', 8], ['Bush 1', 4]]; const kind = [];
  for (const [name, seed] of sp) {
    const t = new Tree(); t.loadPreset(name); t.options.seed = seed * 977; t.options.leaves.count = Math.round(t.options.leaves.count * 2.2); t.options.leaves.size *= .72; t.generate();
    const bx = new THREE.Box3().setFromObject(t), hh = bx.max.y; const L = t.leavesMesh, B = t.branchesMesh; const lm = L.material.map, bm = B.material.map;
    for (const q of [lm, bm]) if (q && !(q.image && q.image.complete && q.image.width)) await new Promise(r => { const s = Date.now(), iv = setInterval(() => { if ((q.image && q.image.width) || Date.now() - s > 8000) { clearInterval(iv); r(); } }, 50); });
    const lg = L.geometry, p = lg.attributes.position, nn = new Float32Array(p.count * 3), c = new THREE.Vector3(0, hh * .5, 0), v = new THREE.Vector3(); // Normalen wie eine Krone: weiches Licht statt flimmernder Blätter
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).sub(c).normalize(); v.y = v.y * .8 + .45; v.normalize(); nn.set([v.x, v.y, v.z], i * 3); } lg.setAttribute('normal', new THREE.BufferAttribute(nn, 3));
    const green = name.startsWith('Pine') ? 0x8a9a78 : name.startsWith('Oak') ? 0x9caf74 : 0xa9b880;
    kind.push({ name, hh, lg, bg: B.geometry, lmat: leafy(new THREE.MeshStandardMaterial({ map: lm, alphaTest: .4, side: THREE.DoubleSide, roughness: .85, color: green })), bmat: new THREE.MeshStandardMaterial({ map: bm, roughness: 1, color: 0x9a8d7e }), list: [] });
    console.log(name, 'Dreiecke', (lg.index.count + B.geometry.index.count) / 3);
  }
  let sd = 99; const rnd = () => ((sd = (sd * 16807) % 2147483647) / 2147483647);
  const far = []; for (const t of trees) { const { x, z } = t.position, h = t.userData.h; if ((x === 8 && z === 16) || (x === -2 && z === 14)) continue; /* Flugbahn frei */ if (Math.hypot(x - 24, z - 6) < 110) kind[t.userData.young ? [3, 2, 0][Math.floor(rnd() * 3)] : Math.floor(rnd() * 3)].list.push([x, z, h * (t.userData.young ? 1.05 : 1), rnd() * 6.3, 1]); else far.push([x, z, h, rnd() * 6.3]); }
  for (const [a, b, z, h, alongZ] of hedges) for (let u = Math.min(a, b); u < Math.max(a, b); u += .75) kind[5].list.push(alongZ ? [z + (rnd() - .5) * .3, u, h * (.85 + .3 * rnd()), rnd() * 6.3, 1.1] : [u, z + (rnd() - .5) * .3, h * (.85 + .3 * rnd()), rnd() * 6.3, 1.1]);
  // Waldstücke und Baumzeilen in der Ferne
  const grove = (cx, cz, rx, rz, n, h) => { for (let i = 0; i < n; i++) { const a = rnd() * 6.283, r = Math.sqrt(rnd()); far.push([cx + Math.cos(a) * r * rx, cz + Math.sin(a) * r * rz, h * (.7 + .6 * rnd()), rnd() * 6.3]); } };
  for (let i = 0; i < 34; i++) { const a = rnd() * 6.283, d = 230 + rnd() * 1100; grove(24 + Math.cos(a) * d, Math.sin(a) * d, 25 + rnd() * 95, 14 + rnd() * 30, 45 + Math.floor(rnd() * 90), 14); }
  const inst = (geo, mat, list, hh, shadow) => { const im = new THREE.InstancedMesh(geo, mat, list.length), o = new THREE.Object3D(), col = new THREE.Color(); list.forEach(([x, z, h, r, wd = 1], i) => { const s = h / hh; o.position.set(x, 0, z); o.rotation.y = r; o.scale.set(s * wd, s, s * wd); o.updateMatrix(); im.setMatrixAt(i, o.matrix); const q = .82 + .36 * rnd(); im.setColorAt(i, col.setRGB(q * (1 + .1 * rnd()), q, q * .95)); }); im.castShadow = im.receiveShadow = shadow; im.frustumCulled = false; scene.add(im); return im; };
  for (const k of kind) if (k.list.length) { inst(k.lg, k.lmat, k.list, k.hh, true); inst(k.bg, k.bmat, k.list, k.hh, true); }
  // ferne Bäume: Impostoren (Baum einmal in eine Textur gerendert, drei gekreuzte Flächen)
  const R = C.renderer, keepT = R.toneMapping; R.toneMapping = THREE.NoToneMapping; const buckets = [0, 1, 2, 4].map(i => ({ k: kind[i], l: [] })); far.forEach(f => buckets[Math.floor(rnd() * 4)].l.push(f));
  for (const { k, l } of buckets) {
    const s2 = new THREE.Scene(), a = new THREE.Mesh(k.lg, new THREE.MeshBasicMaterial({ map: k.lmat.map, alphaTest: .4, side: THREE.DoubleSide, color: k.lmat.color })), b = new THREE.Mesh(k.bg, new THREE.MeshBasicMaterial({ map: k.bmat.map, color: 0x6a5d50 })); s2.add(a, b);
    const w = k.hh * .55, cam = new THREE.OrthographicCamera(-w, w, k.hh * 1.02, 0, .1, k.hh * 6); cam.position.set(0, 0, k.hh * 3); const t = new THREE.WebGLRenderTarget(512, 512, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, samples: 4 });
    const cc = new THREE.Color(); R.getClearColor(cc); const ca = R.getClearAlpha(); R.setClearColor(0x35421f, 0); R.setRenderTarget(t); R.clear(); R.render(s2, cam); R.setRenderTarget(null); R.setClearColor(cc, ca);
    const pos = [], uv = [], nor = [], idx = []; for (let q = 0; q < 3; q++) { const an = q * Math.PI / 3, dx = Math.cos(an) * w, dz = Math.sin(an) * w, o = q * 4; pos.push(-dx, 0, -dz, dx, 0, dz, dx, k.hh * 1.02, dz, -dx, k.hh * 1.02, -dz); uv.push(0, 0, 1, 0, 1, 1, 0, 1); for (let e = 0; e < 4; e++) nor.push(...(e < 2 ? [0, .35, 0] : [0, 1, 0])); idx.push(o, o + 1, o + 2, o, o + 2, o + 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(idx);
    inst(g, leafy(new THREE.MeshStandardMaterial({ map: t.texture, alphaTest: .35, side: THREE.DoubleSide, roughness: 1, color: 0xb0b4a0 })), l, k.hh, false);
  }
  R.toneMapping = keepT;
}
export function update(t, camera, s) {
  sphere.position.copy(camera.position);
  const p = camera.position; camera.near = p.z < 3 && p.z > -16 && p.y < 6 && p.x > 0 ? .12 : p.z < 14 && p.z > 0 ? .5 : 1.5; camera.updateProjectionMatrix();
  if (shadowKey !== (shadowKey = t > 14 && t < 18.6 ? t : 'fix')) C.renderer.shadowMap.needsUpdate = true; C.renderer.shadowMap.autoUpdate = false; // Sonne steht: Schatten nur neu, wenn sich das Tor bewegt
  const L = s.hallI ?? .20; C.intLights.forEach(x => x.l.intensity *= L); C.F2.hall2.intensity *= L; // Hallenlicht an Tageslicht angepasst
  mirror.visible = Math.abs(p.x - mirror.position.x) < 9 && p.z < 16 && p.z > -15 && p.y < 6.5;
}
