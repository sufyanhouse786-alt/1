// "In this town, every house glows with how its owner feels."
import {
  THREE, ground, road, tree, lamp, house, person, flowerProp, stars, sparkles, cameraPath, setTimeOfDay,
  prog, smooth, lerp, easeOut, easeOutBack, blinkAmt, col,
} from './lib.js';

export const DUR = 34;
export const STAGE = { bloom: 0.55, bloomRadius: 0.5, bloomThreshold: 0.85 };

const MOODS = ['#ffd23f', '#ff6fae', '#5aa9ff', '#6ee07a', '#ff9a3c', '#b07cff', '#ffd23f'];
const WALLS = ['#f4e3c8', '#fbe0e6', '#dfe9f7', '#e6f4dc', '#fbe7d0', '#ece2fb', '#f4e3c8'];
const ROOFS = ['#e46a5a', '#c95a8a', '#4f7fc4', '#4f9e6a', '#d9733a', '#8a5ac4', '#e46a5a'];

export function build(stage) {
  const { scene } = stage;
  ground(scene, '#7cc46a');
  road(scene, 37, 4, -4.5);
  const sky = stars(scene);

  const spots = [[-5.2, 4], [5.2, 0], [-5.2, -4], [5.2, -8], [-5.2, -12], [5.2, -16], [-5.2, -20]];
  const houses = spots.map(([x, z], i) => house(scene, {
    x, z, rotY: x < 0 ? Math.PI / 2 : -Math.PI / 2, wall: WALLS[i], roof: ROOFS[i],
    w: 3.2, h: 2.3 + (i % 3) * 0.3, d: 3,
  }));
  const grey = house(scene, { x: 0, z: -26, w: 3.6, h: 2.6, d: 3, wall: '#9a9ca6', roof: '#5b5d68', door: '#4a4650' });
  for (const [x, z, s] of [[-8.5, 8], [8.5, 5], [-8.5, -8], [8.5, -12], [-8.2, -24], [4.2, -27], [-3.8, -28.5], [8.6, -21]]) {
    tree(scene, x, z, s ?? 1.1);
  }
  // dead-ish bushes by the grey house
  tree(scene, 2.9, -25, 0.55, '#7d7a5a');
  tree(scene, -2.9, -24.8, 0.5, '#7d7a5a');
  const lamps = [[-2.6, 6], [2.6, -2], [-2.6, -10], [-2.6, -16.5]].map(([x, z]) => lamp(scene, x, z));

  // couple at the pink house
  const lover1 = person(scene, { body: '#ff7aa8', hair: '#6b3b2a', scale: 0.7 });
  const lover2 = person(scene, { body: '#7ab8ff', hair: '#2b2b38', scale: 0.75 });

  const girl = person(scene, { body: '#ffb03a', hair: '#5a3220', hat: 'bow', height: 0.7, scale: 0.6 });
  const oldman = person(scene, { body: '#7d8597', hair: null, hat: 'beanie', mustache: true, hunch: 0.12, scale: 0.72 });

  const flowers = [];
  const fcols = ['#ff6f91', '#ffd23f', '#b07cff', '#ff9a3c', '#6fd3ff', '#ff6f91', '#ffffff'];
  for (let i = 0; i < 7; i++) {
    const f = flowerProp(fcols[i]);
    f.position.set(0.9 + (i % 4) * 0.32, 0, -23.95 + Math.floor(i / 4) * 0.35);
    f.rotation.y = i * 1.7;
    f.visible = false;
    f.userData.home = f.position.clone();
    f.userData.rot = f.rotation.y;
    scene.add(f);
    flowers.push(f);
  }
  const burst = sparkles(scene, 90, '#ffe28a');

  const cam = [
    { t: 0, pos: [0, 10, 18], look: [0, 1, -8], fov: 46 },
    { t: 4.5, pos: [0.5, 4.5, 6], look: [-2, 1.5, -6], fov: 42 },
    { t: 8.5, pos: [1, 3.2, -10], look: [0, 1.8, -26], fov: 42 },
    { t: 12.4, pos: [1.6, 2.6, -17], look: [0, 1.5, -26], fov: 40 },
    // day
    { t: 12.5, pos: [2.4, 3.6, -14.2], look: [1.0, 0.9, -23.5], fov: 46 },
    { t: 19, pos: [2.0, 3.2, -15.4], look: [0.9, 0.9, -23.5], fov: 44 },
    // night close-up
    { t: 19.01, pos: [2.6, 2.0, -18.6], look: [0.5, 1.0, -24.0], fov: 40 },
    { t: 25.4, pos: [2.0, 1.7, -19.6], look: [0.4, 1.1, -24.0], fov: 40 },
    { t: 28.4, pos: [2.5, 4.5, -16], look: [0, 1.8, -24], fov: 44 },
    { t: 34, pos: [0, 12, -2], look: [0, 1, -18], fov: 48 },
  ];

  return function update(t) {
    // ---------------- time of day
    let k = 1; // night
    if (t >= 12.5 && t < 16.4) k = 0;
    else if (t >= 16.4 && t < 19) k = 0.5 - 0.5 * Math.cos((t - 16.4) / 2.6 * Math.PI * 6);
    setTimeOfDay(stage, k);
    sky.material.opacity = k;
    lamps.forEach(l => l.userData.setOn(k));
    // sun swings during time-lapse
    const sunA = t >= 16.4 && t < 19 ? (t - 16.4) / 2.6 * Math.PI * 6 : 0.6;
    stage.sun.position.set(Math.cos(sunA) * 20, 22, 10 + Math.sin(sunA) * 8);

    // ---------------- mood glow
    const all = prog(t, 28.6, 31);
    houses.forEach((h, i) => {
      const pulse = 0.85 + 0.15 * Math.sin(t * 2 + i);
      h.userData.setGlow(MOODS[i], k * pulse * (1 + 0.4 * all), WALLS[i]);
    });

    // ---------------- grey house
    const flick = t >= 24.4 && t < 25.5 ? (Math.sin(t * 40) > 0.3 ? 0.35 : 0.05) * prog(t, 24.4, 25.0) : 0;
    const gold = easeOutBack(prog(t, 25.5, 26.4), 1.2);
    grey.userData.setGlow('#ffc94a', Math.max(flick, gold * 1.1), '#9a9ca6');
    if (gold > 0) {
      grey.userData.roofMat.color = col('#5b5d68').lerp(col('#e4a24a'), prog(t, 25.5, 26.5));
      grey.userData.wallMat.color = col('#9a9ca6').lerp(col('#f7e2b0'), prog(t, 25.5, 26.5));
    }
    const door = smooth(prog(t, 19.8, 20.8));
    grey.userData.openDoor(door, '#ffcf7a', 0.25 + gold);
    burst.userData.burst(new THREE.Vector3(0, 2.2, -24), prog(t, 25.5, 27.5), 6);

    // ---------------- couple
    lover1.userData.pose({ x: -3.0, z: -4.4, face: Math.PI / 2 + 0.6, look: [0.4, 0], blink: blinkAmt(t, 3), t, headTilt: 0.15 });
    lover2.userData.pose({ x: -3.0, z: -3.4, face: Math.PI / 2 - 0.6, look: [-0.4, 0], blink: blinkAmt(t, 3.4, 1), t, headTilt: -0.15 });

    // ---------------- flowers
    let nFlowers = 0;
    if (t >= 15.4) nFlowers = 1;
    if (t >= 16.4) nFlowers = 1 + Math.min(6, Math.floor((t - 16.4) / 2.6 * 6.5));
    flowers.forEach((f, i) => { f.visible = i < nFlowers; f.position.copy(f.userData.home); f.rotation.set(0, f.userData.rot, 0); });

    // ---------------- girl
    if (t >= 12.5 && t < 19) {
      const walkIn = prog(t, 12.6, 15.0), back = prog(t, 16.0, 18.4);
      let x = lerp(3.2, 1.3, smooth(walkIn)), z = lerp(-18.5, -23.2, smooth(walkIn));
      let face = Math.atan2(1.3 - 3.2, -23.2 + 18.5);
      let walking = walkIn > 0 && walkIn < 1;
      if (t >= 15.0 && t < 16.0) { face = Math.PI; walking = false; }
      if (back > 0) {
        x = lerp(1.3, 3.2, smooth(back)); z = lerp(-23.2, -18.5, smooth(back));
        face = Math.atan2(1.9, 4.7); walking = back < 1;
      }
      const kneel = Math.sin(prog(t, 15.0, 15.9) * Math.PI);
      girl.visible = true;
      girl.userData.pose({ x, z, face, walk: t * 1.8, walking, t, blink: blinkAmt(t, 2.8),
        carry: t < 15.4 ? 1 : 0, bob: -kneel * 0.25, smile: 1 });
    } else if (t >= 27.6) {
      const p = prog(t, 27.6, 29);
      girl.visible = true;
      girl.userData.pose({ x: lerp(4.5, 1.6, smooth(p)), z: lerp(-20, -22.9, smooth(p)), face: p < 1 ? -2.4 : -0.5,
        walk: t * 1.8, walking: p < 1, t, wave: t > 29.2 ? 1 : 0, blink: blinkAmt(t, 2.8), look: [-0.5, 0.2] });
    } else girl.visible = false;

    // ---------------- old man
    if (t >= 20.6) {
      const out = smooth(prog(t, 20.8, 22.0));
      const z = lerp(-25.2, -23.3, out);
      const lookDown = prog(t, 22.0, 22.6);
      const pick = prog(t, 23.2, 23.9);
      const smileK = prog(t, 24.0, 25.6);
      const face = t < 22 ? 0 : lerp(0, 0.7, smooth(prog(t, 22.0, 22.6))) * (1 - prog(t, 25.5, 26.2)) + (t > 28.6 ? 0.6 * prog(t, 28.6, 29.2) : 0);
      oldman.visible = true;
      oldman.userData.pose({ x: 0.1, z, face, walking: out > 0 && out < 1, walk: t * 1.2, t,
        look: [0.6 * lookDown, -0.8 * lookDown * (1 - smileK)], blink: blinkAmt(t, 3.6, 0.5),
        sad: 1 - smileK, smile: lerp(-0.8, 1, smileK), carry: pick > 0.5 ? 1 : 0, bob: -Math.sin(pick * Math.PI) * 0.3,
        open: t > 25.6 && t < 27.5 ? 0.6 : 0, wave: t > 29.4 ? 1 : 0 });
      // the picked flower goes to his hands
      if (pick > 0.5) {
        const f = flowers[0];
        f.visible = true;
        f.position.set(0.1 + Math.sin(face) * 0.42, 0.12, z + Math.cos(face) * 0.42);
        f.rotation.set(0, 0, 0);
      }
    } else oldman.visible = false;

    cameraPath(stage.camera, cam, t);
  };
}
