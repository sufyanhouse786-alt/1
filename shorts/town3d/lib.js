// Toy-town 3D toolkit (three.js). Everything is driven by time t -> fully deterministic frames.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

export { THREE };
export const RW = 720, RH = 1280;

// ---------------------------------------------------------------- math
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const prog = (t, a, b) => (b <= a ? (t >= b ? 1 : 0) : clamp((t - a) / (b - a)));
export const smooth = x => x * x * (3 - 2 * x);
export const easeOut = x => 1 - (1 - x) ** 3;
export const easeIn = x => x ** 3;
export const easeOutBack = (x, s = 1.9) => { x -= 1; return 1 + (s + 1) * x ** 3 + s * x ** 2; };
export const blinkAmt = (t, period = 3.3, phase = 0, dur = 0.16) => {
  const p = (((t + phase) % period) + period) % period;
  return p < dur ? Math.sin((p / dur) * Math.PI) : 0;
};
export const col = h => new THREE.Color(h);
export const mixColor = (a, b, t) => col(a).lerp(col(b), clamp(t));
export function seeded(seed) {
  let s = seed >>> 0;
  return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
}

// ---------------------------------------------------------------- stage
export function makeStage({ bloom = 0.6, bloomRadius = 0.5, bloomThreshold = 0.7 } = {}) {
  const canvas = document.createElement('canvas');
  document.body.appendChild(canvas);
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(RW, RH, false);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.0;
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, RW / RH, 0.1, 400);

  // sky: screen-space gradient canvas
  const skyCanvas = document.createElement('canvas');
  skyCanvas.width = 4; skyCanvas.height = 256;
  const skyTex = new THREE.CanvasTexture(skyCanvas);
  skyTex.colorSpace = THREE.SRGBColorSpace;
  scene.background = skyTex;
  const setSky = (top, bottom) => {
    const g = skyCanvas.getContext('2d');
    const gr = g.createLinearGradient(0, 0, 0, 256);
    gr.addColorStop(0, '#' + col(top).getHexString());
    gr.addColorStop(1, '#' + col(bottom).getHexString());
    g.fillStyle = gr; g.fillRect(0, 0, 4, 256);
    skyTex.needsUpdate = true;
  };

  const hemi = new THREE.HemisphereLight(0xcfe8ff, 0x8a7a5a, 1.2);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xfff1d6, 2.6);
  sun.position.set(12, 22, 10);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  const sc = sun.shadow.camera;
  sc.left = -30; sc.right = 30; sc.top = 30; sc.bottom = -30; sc.near = 1; sc.far = 80;
  sun.shadow.bias = -0.0005;
  sun.shadow.normalBias = 0.03;
  scene.add(sun); scene.add(sun.target);
  scene.fog = new THREE.Fog(0xcfe8ff, 40, 120);

  const composer = new EffectComposer(renderer);
  composer.setPixelRatio(1);
  composer.setSize(RW, RH);
  composer.addPass(new RenderPass(scene, camera));
  const bloomPass = new UnrealBloomPass(new THREE.Vector2(RW, RH), bloom, bloomRadius, bloomThreshold);
  composer.addPass(bloomPass);
  composer.addPass(new OutputPass());

  return {
    renderer, scene, camera, hemi, sun, composer, bloomPass, setSky,
    render() { composer.render(); },
  };
}

// lighting presets blended by k (0 = day, 1 = night)
export function setTimeOfDay(stage, k, { dusk = 0 } = {}) {
  const { hemi, sun, scene, setSky, renderer } = stage;
  const skyTop = mixColor(mixColor('#4fa8ff', '#ff8a5c', dusk), '#0b1036', k);
  const skyBot = mixColor(mixColor('#cdeeff', '#ffd59a', dusk), '#2a2d6b', k);
  setSky(skyTop, skyBot);
  hemi.color = mixColor('#d8ecff', '#6a7cff', k);
  hemi.groundColor = mixColor('#9c8a62', '#1c1a3a', k);
  hemi.intensity = lerp(1.1, 0.55, k);
  sun.color = mixColor(mixColor('#fff1d6', '#ffb070', dusk), '#9fb4ff', k);
  sun.intensity = lerp(2.2, 0.55, k);
  scene.fog.color = mixColor(mixColor('#cdeeff', '#ffd59a', dusk), '#1e2156', k);
  renderer.toneMappingExposure = lerp(1.0, 1.1, k);
}

// ---------------------------------------------------------------- materials
const matCache = new Map();
export function mat(color, opts = {}) {
  const key = color + JSON.stringify(opts);
  if (!opts.unique && matCache.has(key)) return matCache.get(key);
  const m = new THREE.MeshStandardMaterial({ color: col(color), roughness: 0.75, metalness: 0.0, ...opts });
  delete m.unique;
  if (!opts.unique) matCache.set(key, m);
  return m;
}
export function mesh(geo, material, { shadow = true, receive = true } = {}) {
  const m = new THREE.Mesh(geo, material);
  m.castShadow = shadow; m.receiveShadow = receive;
  return m;
}
export const rbox = (w, h, d, r = 0.12, seg = 3) => new RoundedBoxGeometry(w, h, d, seg, r);

// ---------------------------------------------------------------- ground & props
export function ground(scene, color = '#8fd46b', size = 200) {
  const g = mesh(new THREE.PlaneGeometry(size, size), mat(color), { shadow: false });
  g.rotation.x = -Math.PI / 2;
  scene.add(g);
  return g;
}

export function road(scene, length, width = 4, z = 0, color = '#8b8fa3') {
  const r = mesh(new THREE.PlaneGeometry(width, length), mat(color), { shadow: false });
  r.rotation.x = -Math.PI / 2;
  r.position.set(0, 0.01, z);
  scene.add(r);
  // dashed centre line
  for (let i = -length / 2 + 1; i < length / 2; i += 3) {
    const d = mesh(new THREE.PlaneGeometry(0.18, 1.2), mat('#f6f1d8'), { shadow: false });
    d.rotation.x = -Math.PI / 2;
    d.position.set(0, 0.02, z + i);
    scene.add(d);
  }
  return r;
}

export function tree(scene, x, z, s = 1, color = '#4fbf6a') {
  const g = new THREE.Group();
  const trunk = mesh(new THREE.CylinderGeometry(0.15 * s, 0.2 * s, 1.0 * s, 8), mat('#8a5a3c'));
  trunk.position.y = 0.5 * s;
  g.add(trunk);
  const crown = mesh(new THREE.IcosahedronGeometry(0.9 * s, 1), mat(color, { flatShading: true }));
  crown.position.y = 1.5 * s;
  g.add(crown);
  const crown2 = mesh(new THREE.IcosahedronGeometry(0.6 * s, 1), mat(color, { flatShading: true }));
  crown2.position.set(0.3 * s, 2.1 * s, 0.1 * s);
  g.add(crown2);
  g.position.set(x, 0, z);
  scene.add(g);
  return g;
}

export function lamp(scene, x, z) {
  const g = new THREE.Group();
  const pole = mesh(new THREE.CylinderGeometry(0.06, 0.08, 2.6, 8), mat('#3d3f55'));
  pole.position.y = 1.3;
  g.add(pole);
  const bulbMat = mat('#ffe7a8', { emissive: col('#ffcf6a'), emissiveIntensity: 0, unique: true });
  const bulb = mesh(new THREE.SphereGeometry(0.22, 16, 12), bulbMat, { shadow: false });
  bulb.position.y = 2.7;
  g.add(bulb);
  g.position.set(x, 0, z);
  scene.add(g);
  g.userData.setOn = k => { bulbMat.emissiveIntensity = 2.5 * k; };
  return g;
}

// ---------------------------------------------------------------- house
// A cute house whose walls can glow (mood colour) and windows light up.
export function house(scene, { x = 0, z = 0, w = 3, h = 2.4, d = 3, wall = '#f4e3c8', roof = '#e46a5a', rotY = 0, door = '#7a4b35' } = {}) {
  const g = new THREE.Group();
  const wallMat = mat(wall, { emissive: col('#000000'), emissiveIntensity: 1, unique: true });
  const body = mesh(rbox(w, h, d, 0.12), wallMat);
  body.position.y = h / 2;
  g.add(body);
  // gable roof: triangular prism
  const shape = new THREE.Shape();
  shape.moveTo(-w / 2 - 0.3, 0); shape.lineTo(w / 2 + 0.3, 0); shape.lineTo(0, h * 0.6); shape.lineTo(-w / 2 - 0.3, 0);
  const roofGeo = new THREE.ExtrudeGeometry(shape, { depth: d + 0.5, bevelEnabled: true, bevelThickness: 0.08, bevelSize: 0.08, bevelSegments: 2 });
  roofGeo.translate(0, 0, -(d + 0.5) / 2);
  const roofMat = mat(roof, { unique: true });
  const rf = mesh(roofGeo, roofMat);
  rf.position.y = h - 0.02;
  g.add(rf);
  // chimney
  const ch = mesh(rbox(0.45, 1.0, 0.45, 0.06), mat('#b86b55'));
  ch.position.set(w * 0.25, h + 0.6, -d * 0.15);
  g.add(ch);
  // door
  const doorPivot = new THREE.Group();
  doorPivot.position.set(-0.4, 0, d / 2 + 0.02);
  const dr = mesh(rbox(0.8, 1.35, 0.1, 0.05), mat(door, { unique: true }));
  dr.position.set(0.4, 0.68, 0);
  doorPivot.add(dr);
  const knob = mesh(new THREE.SphereGeometry(0.06, 8, 8), mat('#ffd36a', { metalness: 0.6, roughness: 0.3 }));
  knob.position.set(0.68, 0.68, 0.07);
  doorPivot.add(knob);
  g.add(doorPivot);
  // door interior glow (visible when door opens)
  const insideMat = new THREE.MeshBasicMaterial({ color: col('#000000') });
  const inside = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 1.35), insideMat);
  inside.position.set(0, 0.68, d / 2 + 0.005);
  g.add(inside);
  // windows (shared glow material)
  const winMat = mat('#2c3150', { emissive: col('#ffd27a'), emissiveIntensity: 0, unique: true });
  const frameMat = mat('#ffffff');
  for (const sx of [-1, 1]) {
    const wx = sx * w * 0.3;
    if (Math.abs(wx) < 0.7) continue;
    const fr = mesh(rbox(0.82, 0.82, 0.1, 0.04), frameMat);
    fr.position.set(wx, h * 0.6, d / 2 + 0.03);
    g.add(fr);
    const wn = mesh(new THREE.PlaneGeometry(0.66, 0.66), winMat, { shadow: false });
    wn.position.set(wx, h * 0.6, d / 2 + 0.09);
    g.add(wn);
  }
  // round attic window
  const aw = mesh(new THREE.CircleGeometry(0.28, 20), winMat, { shadow: false });
  aw.position.set(0, h + h * 0.22, d / 2 + 0.28);
  g.add(aw);

  g.position.set(x, 0, z);
  g.rotation.y = rotY;
  scene.add(g);

  // optional mood light
  const light = new THREE.PointLight(0xffffff, 0, 9, 1.6);
  light.position.set(0, h * 0.6, d / 2 + 1.2);
  g.add(light);

  g.userData = {
    wallMat, roofMat, winMat, insideMat, doorPivot, light, body, roof: rf,
    // glow the whole house in a colour, k = 0..1
    setGlow(color, k, wallBase = wall) {
      const c = col(color);
      wallMat.color = mixColor(wallBase, color, 0.35 * k);
      wallMat.emissive = c.clone().multiplyScalar(0.6 * k);
      winMat.emissive = c.clone().lerp(col('#ffffff'), 0.3);
      winMat.emissiveIntensity = 2.2 * k;
      light.color = c;
      light.intensity = 9 * k;
    },
    setWindows(color, k) {
      winMat.emissive = col(color);
      winMat.emissiveIntensity = 2.5 * k;
    },
    openDoor(k, glowColor = '#ffcf7a', glowK = 1) {
      doorPivot.rotation.y = -1.6 * k;
      insideMat.color = col(glowColor).multiplyScalar(glowK * k);
    },
  };
  return g;
}

// ---------------------------------------------------------------- characters
// Bean-shaped toy person. Driven by pose(): position, facing, walk phase, expressions.
export function person(scene, { body = '#ff8fa3', skin = '#ffd9b8', height = 1.0, hair = '#3b2a20', hat = null,
  mustache = false, hunch = 0, eyeScale = 1, scale = 1, sash = null } = {}) {
  const root = new THREE.Group();
  const g = new THREE.Group();
  root.add(g);
  const H = height;
  const bodyMesh = mesh(new THREE.CapsuleGeometry(0.42, 0.55 * H, 6, 16), mat(body, { unique: true }));
  bodyMesh.position.y = 0.42 + 0.275 * H + 0.08;
  g.add(bodyMesh);
  if (sash) {
    const s = mesh(new THREE.TorusGeometry(0.44, 0.06, 8, 24), mat(sash));
    s.position.y = bodyMesh.position.y + 0.05;
    s.rotation.set(Math.PI / 2, 0.6, 0);
    g.add(s);
  }
  // legs
  const legMat = mat('#3a3d55');
  const legs = [];
  for (const sx of [-1, 1]) {
    const leg = mesh(new THREE.CapsuleGeometry(0.12, 0.22, 4, 8), legMat);
    leg.position.set(sx * 0.18, 0.2, 0);
    g.add(leg); legs.push(leg);
  }
  // arms (pivot at shoulder)
  const arms = [];
  for (const sx of [-1, 1]) {
    const pv = new THREE.Group();
    pv.position.set(sx * 0.42, bodyMesh.position.y + 0.18 * H, 0);
    const arm = mesh(new THREE.CapsuleGeometry(0.1, 0.38, 4, 8), mat(body));
    arm.position.y = -0.26;
    pv.add(arm);
    const hand = mesh(new THREE.SphereGeometry(0.12, 12, 10), mat(skin));
    hand.position.y = -0.52;
    pv.add(hand);
    pv.rotation.z = sx * 0.25;
    g.add(pv); arms.push(pv);
  }
  // head
  const head = new THREE.Group();
  head.position.y = bodyMesh.position.y + 0.42 + 0.275 * H + 0.38;
  g.add(head);
  const headMesh = mesh(new THREE.SphereGeometry(0.5, 32, 24), mat(skin));
  headMesh.scale.set(1, 0.95, 0.95);
  head.add(headMesh);
  if (hair) {
    const hairMesh = mesh(new THREE.SphereGeometry(0.52, 32, 16, 0, Math.PI * 2, 0, Math.PI * 0.42), mat(hair));
    hairMesh.rotation.x = -0.25;
    head.add(hairMesh);
  }
  // eyes
  const eyeWhite = mat('#ffffff', { roughness: 0.3 });
  const pupilMat = mat('#1d1b2e', { roughness: 0.2 });
  const eyes = [];
  for (const sx of [-1, 1]) {
    const e = new THREE.Group();
    e.position.set(sx * 0.17, 0.05, 0.42);
    const w = mesh(new THREE.SphereGeometry(0.11 * eyeScale, 16, 12), eyeWhite, { shadow: false });
    w.scale.z = 0.6;
    e.add(w);
    const p = mesh(new THREE.SphereGeometry(0.065 * eyeScale, 12, 10), pupilMat, { shadow: false });
    p.position.z = 0.06;
    e.add(p);
    const hl = mesh(new THREE.SphereGeometry(0.02 * eyeScale, 8, 6), mat('#ffffff'), { shadow: false });
    hl.position.set(0.025, 0.03, 0.11);
    e.add(hl);
    e.userData.pupil = p;
    head.add(e); eyes.push(e);
  }
  // cheeks
  for (const sx of [-1, 1]) {
    const c = mesh(new THREE.SphereGeometry(0.07, 12, 8), mat('#ff9aa8', { transparent: true, opacity: 0.6 }), { shadow: false });
    c.scale.set(1.3, 0.7, 0.4);
    c.position.set(sx * 0.29, -0.1, 0.4);
    head.add(c);
  }
  // mouth: torus arc (smile) — rotate to frown
  const mouthMat = mat('#5a2430');
  const mouth = mesh(new THREE.TorusGeometry(0.09, 0.022, 8, 16, Math.PI), mouthMat, { shadow: false });
  mouth.position.set(0, -0.16, 0.46);
  mouth.rotation.z = Math.PI; // smile
  head.add(mouth);
  const mouthO = mesh(new THREE.SphereGeometry(0.07, 12, 10), mouthMat, { shadow: false });
  mouthO.position.set(0, -0.18, 0.44);
  mouthO.scale.set(1, 1.2, 0.5);
  mouthO.visible = false;
  head.add(mouthO);
  if (mustache) {
    for (const sx of [-1, 1]) {
      const m = mesh(new THREE.CapsuleGeometry(0.045, 0.14, 4, 8), mat('#e8e8ee'), { shadow: false });
      m.rotation.z = sx * 1.25;
      m.position.set(sx * 0.09, -0.1, 0.47);
      head.add(m);
    }
  }
  if (hat === 'top') {
    const brim = mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.05, 24), mat('#222233'));
    brim.position.y = 0.38;
    head.add(brim);
    const top = mesh(new THREE.CylinderGeometry(0.33, 0.35, 0.55, 24), mat('#222233'));
    top.position.y = 0.66;
    head.add(top);
    const band = mesh(new THREE.CylinderGeometry(0.355, 0.355, 0.1, 24), mat('#d63a4a'));
    band.position.y = 0.47;
    head.add(band);
  } else if (hat === 'bow') {
    for (const sx of [-1, 1]) {
      const b = mesh(new THREE.ConeGeometry(0.13, 0.25, 12), mat('#ff5f8f'));
      b.rotation.z = sx * Math.PI / 2;
      b.position.set(0.25 + sx * 0.12, 0.38, 0.1);
      head.add(b);
    }
  } else if (hat === 'beanie') {
    const b = mesh(new THREE.SphereGeometry(0.54, 24, 12, 0, Math.PI * 2, 0, Math.PI * 0.45), mat('#6b7a8f'));
    b.position.y = 0.04;
    head.add(b);
    const pom = mesh(new THREE.SphereGeometry(0.12, 12, 10), mat('#d9dde6'));
    pom.position.y = 0.58;
    head.add(pom);
  }
  g.rotation.x = hunch;
  root.scale.setScalar(scale);
  scene.add(root);

  const state = { look: [0, 0] };
  root.userData = {
    head, arms, legs, eyes, mouth, mouthO, bodyMesh, inner: g,
    // all-in-one pose update
    pose({ x, z, y = 0, face = 0, walk = 0, walking = false, look = [0, 0], blink = 0, smile = 1, open = 0,
      wave = 0, armsUp = 0, headTilt = 0, bob = 0, sad = 0, t = 0, carry = 0 }) {
      root.position.set(x, y, z);
      root.rotation.y = face;
      const sw = walking ? Math.sin(walk * Math.PI * 2) : 0;
      g.position.y = (walking ? Math.abs(Math.cos(walk * Math.PI * 2)) * 0.08 : 0) + bob;
      legs[0].position.z = sw * 0.15; legs[1].position.z = -sw * 0.15;
      arms[0].rotation.x = sw * 0.6; arms[1].rotation.x = -sw * 0.6;
      arms[0].rotation.z = -0.25 - armsUp * 2.4;
      arms[1].rotation.z = 0.25 + armsUp * 2.4 + wave * (2.3 + Math.sin(t * 14) * 0.35);
      if (carry) { arms[0].rotation.x = -1.2 * carry; arms[1].rotation.x = -1.2 * carry; }
      head.rotation.z = headTilt;
      head.rotation.x = sad * 0.35;
      for (const e of eyes) {
        e.scale.y = Math.max(0.08, 1 - blink);
        e.userData.pupil.position.x = look[0] * 0.04;
        e.userData.pupil.position.y = look[1] * 0.04;
      }
      mouth.visible = open < 0.1;
      mouthO.visible = open >= 0.1;
      mouthO.scale.set(1, 0.6 + open, 0.5);
      // smile 1 -> frown -1
      mouth.rotation.z = smile >= 0 ? Math.PI : 0;
      mouth.scale.y = Math.max(0.3, Math.abs(smile));
      mouth.position.y = smile >= 0 ? -0.14 : -0.22;
    },
  };
  return root;
}

// little flower prop
export function flowerProp(color = '#ff6f91') {
  const g = new THREE.Group();
  const stem = mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.5, 6), mat('#3e9d55'));
  stem.position.y = 0.25;
  g.add(stem);
  for (let i = 0; i < 6; i++) {
    const p = mesh(new THREE.SphereGeometry(0.09, 10, 8), mat(color));
    const a = (i / 6) * Math.PI * 2;
    p.position.set(Math.cos(a) * 0.1, 0.52, Math.sin(a) * 0.1);
    p.scale.y = 0.5;
    g.add(p);
  }
  const c = mesh(new THREE.SphereGeometry(0.06, 10, 8), mat('#ffd23f'));
  c.position.y = 0.54;
  g.add(c);
  return g;
}

export function stars(scene, n = 400, seed = 3) {
  const r = seeded(seed);
  const pos = [];
  for (let i = 0; i < n; i++) {
    const th = r() * Math.PI * 2, ph = r() * 0.45 * Math.PI;
    const R = 150;
    pos.push(Math.cos(th) * Math.cos(ph) * R, Math.sin(ph) * R + 8, Math.sin(th) * Math.cos(ph) * R);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  const m = new THREE.PointsMaterial({ color: 0xffffff, size: 1.3, sizeAttenuation: true, transparent: true, opacity: 0, fog: false });
  const p = new THREE.Points(geo, m);
  scene.add(p);
  return p;
}

let _dot = null;
function dotTexture() {
  if (_dot) return _dot;
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const x = c.getContext('2d');
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.4, 'rgba(255,255,255,0.9)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64);
  _dot = new THREE.CanvasTexture(c);
  return _dot;
}

// sparkle burst particles (deterministic)
export function sparkles(scene, n = 60, color = '#ffe28a', seed = 7) {
  const r = seeded(seed);
  const dirs = [];
  const geo = new THREE.BufferGeometry();
  const pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) dirs.push([r() * 2 - 1, r() * 1.2 + 0.2, r() * 2 - 1, r() * 0.6 + 0.6]);
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const m = new THREE.PointsMaterial({ color: col(color), size: 0.3, transparent: true, opacity: 0, depthWrite: false, fog: false, map: dotTexture(), alphaTest: 0.01 });
  const pts = new THREE.Points(geo, m);
  scene.add(pts);
  pts.userData.burst = (origin, p, spread = 4) => {
    for (let i = 0; i < n; i++) {
      const [dx, dy, dz, sp] = dirs[i];
      const q = easeOut(p) * spread * sp;
      pos[i * 3] = origin.x + dx * q;
      pos[i * 3 + 1] = origin.y + dy * q - p * p * 1.5;
      pos[i * 3 + 2] = origin.z + dz * q;
    }
    geo.attributes.position.needsUpdate = true;
    m.opacity = p > 0 && p < 1 ? Math.min(1, (1 - p) * 2) : 0;
  };
  return pts;
}

// camera helper: keyframes [{t, pos:[x,y,z], look:[x,y,z], fov}]
export function cameraPath(camera, keys, t) {
  let i = 0;
  while (i < keys.length - 1 && t >= keys[i + 1].t) i++;
  const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
  const k = a === b ? 0 : smooth(prog(t, a.t, b.t));
  const L = (u, v) => u.map((x, j) => lerp(x, v[j], k));
  const p = L(a.pos, b.pos), l = L(a.look, b.look);
  camera.position.set(...p);
  camera.fov = lerp(a.fov ?? 40, b.fov ?? 40, k);
  camera.updateProjectionMatrix();
  camera.lookAt(...l);
}
