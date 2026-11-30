// "In this town, every time you lie, your house shrinks."
import {
  THREE, ground, tree, lamp, house, person, sparkles, cameraPath, setTimeOfDay, mesh, mat, rbox, col,
  prog, smooth, lerp, easeOut, easeOutBack, blinkAmt, seeded,
} from './lib.js';

export const DUR = 32;
export const STAGE = { bloom: 0.35, bloomRadius: 0.4, bloomThreshold: 0.9 };

function dog(scene) {
  const g = new THREE.Group();
  const fur = mat('#c98a4b');
  const body = mesh(new THREE.CapsuleGeometry(0.22, 0.4, 6, 12), fur);
  body.rotation.z = Math.PI / 2;
  body.position.y = 0.35;
  g.add(body);
  const head = new THREE.Group();
  head.position.set(0.42, 0.62, 0);
  g.add(head);
  head.add(mesh(new THREE.SphereGeometry(0.22, 20, 16), fur));
  const snout = mesh(new THREE.SphereGeometry(0.11, 12, 10), mat('#e8c49a'));
  snout.position.set(0.18, -0.05, 0);
  head.add(snout);
  const nose = mesh(new THREE.SphereGeometry(0.045, 8, 8), mat('#222'));
  nose.position.set(0.29, -0.02, 0);
  head.add(nose);
  for (const s of [-1, 1]) {
    const ear = mesh(new THREE.CapsuleGeometry(0.06, 0.14, 4, 8), mat('#8a5a2c'));
    ear.position.set(-0.02, 0.1, s * 0.2);
    ear.rotation.x = s * 0.5;
    head.add(ear);
    const e = mesh(new THREE.SphereGeometry(0.045, 10, 8), mat('#1d1b2e'));
    e.position.set(0.15, 0.07, s * 0.09);
    head.add(e);
    const leg = mesh(new THREE.CapsuleGeometry(0.06, 0.15, 4, 8), fur);
    leg.position.set(s * 0.2, 0.12, 0.1);
    g.add(leg);
    const leg2 = leg.clone();
    leg2.position.z = -0.1;
    g.add(leg2);
  }
  const tail = mesh(new THREE.CapsuleGeometry(0.04, 0.2, 4, 8), fur);
  tail.position.set(-0.42, 0.5, 0);
  tail.rotation.z = -0.8;
  g.add(tail);
  scene.add(g);
  g.userData = { head, tail };
  return g;
}

function drawingBoard() {
  const c = document.createElement('canvas');
  c.width = 256; c.height = 200;
  const x = c.getContext('2d');
  x.fillStyle = '#fffdf5'; x.fillRect(0, 0, 256, 200);
  const r = seeded(5);
  x.lineWidth = 6; x.lineCap = 'round';
  // terrible scribble portrait
  for (const color of ['#e8433f', '#2f6fdb', '#2fa84f', '#8a3fd1', '#f2a31b']) {
    x.strokeStyle = color; x.beginPath();
    x.moveTo(40 + r() * 170, 30 + r() * 140);
    for (let i = 0; i < 6; i++) x.lineTo(30 + r() * 190, 20 + r() * 160);
    x.stroke();
  }
  x.strokeStyle = '#222'; x.beginPath(); x.arc(128, 80, 40, 0, 7); x.stroke();
  x.beginPath(); x.moveTo(128, 120); x.lineTo(128, 175); x.moveTo(90, 140); x.lineTo(170, 130); x.stroke();
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  const g = new THREE.Group();
  const frame = mesh(rbox(0.9, 0.72, 0.05, 0.03), mat('#c98a4b'));
  g.add(frame);
  const pic = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.62), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9 }));
  pic.position.z = 0.03;
  g.add(pic);
  return g;
}

export function build(stage) {
  const { scene } = stage;
  ground(scene, '#8fd46b');
  const plaza = mesh(new THREE.CircleGeometry(7, 48), mat('#e9dcc4'), { shadow: false });
  plaza.rotation.x = -Math.PI / 2;
  plaza.position.y = 0.01;
  scene.add(plaza);
  const ring = mesh(new THREE.RingGeometry(6.8, 7.2, 64), mat('#c9b48f'), { shadow: false });
  ring.rotation.x = -Math.PI / 2;
  ring.position.y = 0.015;
  scene.add(ring);

  // the town: houses of honest-ish sizes
  const town = [
    [-8.5, -9.5, 2.0, 0.5, '#fbe0e6', '#c95a8a'], // grandma's mansion
    [0, -13, 1.1, 0, '#e6f4dc', '#4f9e6a'],
    [-12, 1, 0.8, 1.4, '#dfe9f7', '#4f7fc4'],
    [11, 4, 0.55, -1.6, '#fbe7d0', '#d9733a'],
    [-10, 9, 1.2, 2.2, '#ece2fb', '#8a5ac4'],
    [9.5, -13, 0.7, -0.4, '#f4e3c8', '#e46a5a'],
  ];
  const houses = town.map(([x, z, s, r, w, rf]) => {
    const h = house(scene, { x, z, rotY: r, wall: w, roof: rf });
    h.scale.setScalar(s);
    return h;
  });
  const mayorHouse = house(scene, { x: 7.2, z: -6.2, rotY: -0.7, wall: '#fff4d6', roof: '#3a4a8a', door: '#5a3a2a' });
  const doghouse = house(scene, { x: 8.9, z: -5.4, rotY: -1.2, wall: '#e9c39a', roof: '#b0483a', w: 3, h: 2.4, d: 3 });
  doghouse.scale.setScalar(0.42);
  const rex = dog(scene);
  for (const [x, z, s] of [[-4, -14, 1.3], [4, -16, 1.1], [13, -8, 1.2], [-14, -6, 1.3], [14, 10, 1.1], [-5, 13, 1.2]]) tree(scene, x, z, s);
  [[-6.5, 4], [6.5, 4]].forEach(([x, z]) => lamp(scene, x, z));

  // podium + characters
  const podium = mesh(rbox(1.4, 1.1, 0.9, 0.1), mat('#7a4b35'));
  podium.position.set(0, 0.55, -2.6);
  scene.add(podium);
  const star = mesh(new THREE.CircleGeometry(0.22, 5), mat('#ffd23f', { emissive: col('#806000') }), { shadow: false });
  star.position.set(0, 0.65, -2.14);
  scene.add(star);
  const mayor = person(scene, { body: '#3a4a8a', hat: 'top', hair: '#2b2b38', sash: '#d63a4a', scale: 0.8 });
  const grandma = person(scene, { body: '#c77dff', hair: '#e8e8ee', hat: 'bow', scale: 0.72, hunch: 0.1 });
  const kid = person(scene, { body: '#ff9a3c', hair: '#5a3220', height: 0.7, scale: 0.58 });
  const board = drawingBoard();
  scene.add(board);
  const r = seeded(9);
  const crowdCols = ['#ff7aa8', '#7ab8ff', '#6ee07a', '#ffd23f', '#b07cff', '#ff9a3c', '#6fd3ff'];
  const crowd = crowdCols.map((c, i) => ({
    p: person(scene, { body: c, hair: ['#3b2a20', '#2b2b38', '#e0b050', '#8a3a20'][i % 4], scale: 0.62 + r() * 0.12, hat: i % 3 === 0 ? 'bow' : null }),
    x: -3 + (i % 4) * 2 + (i > 3 ? 1 : 0) + (r() - 0.5) * 0.5, z: 1.5 + Math.floor(i / 4) * 1.6 + (r() - 0.5) * 0.4, ph: r() * 5,
  }));
  const burst = sparkles(scene, 70, '#ffe28a');
  const poof = sparkles(scene, 50, '#ffffff', 21);

  const mayorPos = [5.69, -6.25];
  const cam = [
    { t: 0, pos: [3, 17, 21], look: [0, 0, -4], fov: 50 },
    { t: 4.0, pos: [-7, 11, 15], look: [-3, 0.5, -5], fov: 48 },
    { t: 4.01, pos: [-0.5, 2.4, 6.0], look: [-7.6, 3.2, -8.8], fov: 50 },
    { t: 8.0, pos: [-1.6, 2.8, 4.6], look: [-7.8, 3.4, -9.0], fov: 50 },
    { t: 8.01, pos: [1.5, 4.2, 9.5], look: [0, 1.4, -2.5], fov: 44 },
    { t: 11.8, pos: [0.6, 3.2, 6.8], look: [0, 1.6, -2.6], fov: 42 },
    { t: 11.81, pos: [0.2, 2.0, 1.4], look: [0, 1.75, -2.7], fov: 36 },
    { t: 14.2, pos: [0.0, 2.0, 0.9], look: [0, 1.75, -2.7], fov: 36 },
    { t: 14.21, pos: [3.0, 2.4, -0.2], look: [7.6, 0.9, -5.6], fov: 48 },
    { t: 16.0, pos: [3.3, 2.2, -0.6], look: [7.6, 0.8, -5.6], fov: 48 },
    { t: 16.01, pos: [-0.3, 2.0, 1.2], look: [0, 1.75, -2.7], fov: 36 },
    { t: 18.2, pos: [-0.1, 2.0, 0.8], look: [0, 1.75, -2.7], fov: 36 },
    { t: 18.21, pos: [4.9, 1.6, -2.2], look: [7.8, 0.4, -5.7], fov: 44 },
    { t: 20.2, pos: [5.1, 1.5, -2.6], look: [7.8, 0.35, -5.7], fov: 44 },
    { t: 20.21, pos: [3.3, 1.7, -1.8], look: [6.3, 0.7, -6.2], fov: 46 },
    { t: 24.1, pos: [3.6, 1.6, -2.3], look: [6.3, 0.6, -6.2], fov: 46 },
    { t: 24.11, pos: [3.0, 1.6, -2.0], look: [5.6, 0.8, -6.3], fov: 46 },
    { t: 29.3, pos: [3.3, 1.6, -2.5], look: [5.8, 0.8, -6.3], fov: 46 },
    { t: 32, pos: [1.8, 3.4, 0.0], look: [6.0, 0.8, -6.2], fov: 50 },
  ];

  return function update(t) {
    const dusk = t >= 20.2 && t < 24.1;
    setTimeOfDay(stage, dusk ? 0.55 : 0, { dusk: dusk ? 1 : 0 });
    stage.sun.position.set(14, 20, 12);

    // mayor's house size: lies shrink it, truth grows it
    let s = 1;
    const pop = (a, from, to) => lerp(from, to, easeOutBack(prog(t, a, a + 0.45), 2.2));
    if (t >= 14.6) s = pop(14.6, 1, 0.62);
    if (t >= 18.6) s = pop(18.6, 0.62, 0.26);
    if (t >= 29.5) s = pop(29.5, 0.26, 0.62);
    const wob = (a) => (t >= a && t < a + 0.6 ? Math.sin((t - a) * 30) * 0.06 * (1 - (t - a) / 0.6) : 0);
    const w = wob(14.6) + wob(18.6) + wob(29.5);
    mayorHouse.scale.set(s * (1 + w), s * (1 - w), s * (1 + w));
    poof.userData.burst(new THREE.Vector3(7.2, 1.5 * s, -6.2), Math.max(prog(t, 14.6, 15.6) * (t < 18 ? 1 : 0), prog(t, 18.6, 19.6)), 3);
    burst.userData.burst(new THREE.Vector3(7.2, 1.0, -6.2), prog(t, 29.5, 31.0), 4);
    houses.forEach(h => h.userData.setWindows('#ffd27a', dusk ? 1 : 0));
    mayorHouse.userData.setWindows('#ffd27a', dusk ? 1 : 0);

    // dog
    rex.position.set(9.5, 0, -4.2);
    rex.rotation.y = t > 18.2 ? 2.4 : 2.0;
    rex.userData.tail.rotation.x = Math.sin(t * 12) * 0.6;
    rex.userData.head.rotation.z = t > 18.6 && t < 24 ? 0.25 : 0;

    // grandma waves in front of her mansion
    grandma.userData.pose({ x: -6.6, z: -6.6, face: 0.75, wave: t > 4.3 && t < 8 ? 1 : 0, t, blink: blinkAmt(t, 3.1), look: [0.5, 0] });

    // crowd
    crowd.forEach(({ p, x, z, ph }) => {
      const cheer = t > 10.0 && t < 11.6 ? Math.abs(Math.sin(t * 9 + ph)) * 0.2 : 0;
      const gasp = (t > 14.2 && t < 16) || (t > 18.2 && t < 20.2);
      p.visible = t < 20.2;
      p.userData.pose({ x, z, face: Math.PI + Math.atan2(x, z + 2.6) * -1, t, bob: cheer, armsUp: cheer > 0 ? 0.6 : 0,
        blink: blinkAmt(t, 3 + ph * 0.2, ph), open: gasp ? 0.6 : 0, look: [0, 0.2] });
    });

    // mayor
    const talking = (a, b) => t > a && t < b ? Math.abs(Math.sin(t * 13)) * 0.8 : 0;
    if (t < 20.2) {
      const sweat = t > 16 && t < 18.2;
      mayor.userData.pose({ x: 0, z: -3.3, y: 0.0, face: 0, t, blink: blinkAmt(t, 2.6),
        open: talking(11.9, 14.0) + talking(16.1, 18.0) + (t > 8 && t < 11.6 ? talking(8.2, 11.4) * 0.6 : 0),
        armsUp: t > 12.6 && t < 13.6 ? 0.7 : 0, wave: t > 9 && t < 10.5 ? 1 : 0,
        headTilt: sweat ? Math.sin(t * 3) * 0.05 : 0, look: [0, -0.2] });
      mayor.position.y = 0.3; // standing behind podium on a little step
      mayor.position.z = -3.6;
    } else {
      // at home with the tiny house
      const night = t < 24.1;
      const crouch = night ? Math.sin(prog(t, 21.6, 23.0) * Math.PI) * 0.35 : 0;
      const cheer = t > 29.6;
      mayor.userData.pose({ x: mayorPos[0], z: mayorPos[1], face: night ? 0.4 : (cheer ? -0.5 : (t < 27.2 || t >= 28.4 ? -1.5 : 0.5)), t,
        blink: blinkAmt(t, 2.6), sad: night ? 1 : 0, smile: night ? -0.8 : (cheer ? 1 : -0.2),
        open: talking(27.3, 29.2) + (cheer ? 0.6 : 0), bob: -crouch, armsUp: cheer ? 1 : 0, look: [0, night ? -0.8 : 0] });
    }

    // kid with the drawing
    if (t >= 24.1) {
      const walk = prog(t, 24.1, 25.4);
      const kx = lerp(2.4, 4.48, smooth(walk)), kz = lerp(-3.6, -6.98, smooth(walk));
      kid.visible = true; board.visible = true;
      const crushed = t > 29.4;
      kid.userData.pose({ x: kx, z: kz, face: walk < 1 ? 2.6 : 0.6, walking: walk < 1, walk: t * 1.8, t, carry: 1,
        blink: blinkAmt(t, 2.9), smile: crushed ? -1 : 1, open: crushed ? 0.5 : (t > 25.6 && t < 27 ? Math.abs(Math.sin(t * 12)) * 0.6 : 0),
        sad: crushed ? 0.8 : 0, look: [0, 0.4] });
      const fa = walk < 1 ? 2.6 : 0.85;
      board.position.set(kx + Math.sin(fa) * 0.5, 0.62, kz + Math.cos(fa) * 0.5);
      board.rotation.set(0, fa, 0);
    } else { kid.visible = false; board.visible = false; }

    cameraPath(stage.camera, cam, t);
  };
}
