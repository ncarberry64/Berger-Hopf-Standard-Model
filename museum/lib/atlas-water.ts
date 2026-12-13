import { smooth } from './atlas-motion.ts';

// This last frame is also the initial arrangement for the next slice.
const vapor = [
  { x: 43, y: 37, angle: 28 },
  { x: 158, y: 31, angle: -62 },
  { x: 286, y: 30, angle: 107 },
  { x: 71, y: 102, angle: 155 },
  { x: 193, y: 95, angle: 44 },
  { x: 321, y: 94, angle: 6 },
  { x: 40, y: 164, angle: 71 },
  { x: 143, y: 159, angle: 192 },
  { x: 274, y: 160, angle: -43 },
];

// Trace a schematic 2-D gas in both directions from the shared frame. Equal-mass
// disks exchange the normal components of velocity on contact. Recording
// just the changes in direction makes the result deterministic on seeking.
function traceVapor(direction: number, steps: number) {
  const velocity = [
    [39, 22],
    [27, -43],
    [-44, 26],
    [-32, 37],
    [-10, -16],
    [20, -38],
    [30, -36],
    [-46, -19],
    [-23, 41],
  ];
  const bodies = vapor.map(({ x, y }, i) => ({
    x,
    y,
    vx: direction * velocity[i][0],
    vy: direction * velocity[i][1],
  }));
  const turns = bodies.map((p) => [{ ...p, time: 0 }]);
  for (let k = 1; k <= steps; k++) {
    for (const p of bodies) {
      p.x += p.vx / 100;
      p.y += p.vy / 100;
      if (p.x < 20 || p.x > 340) p.vx *= -1;
      if (p.y < 20 || p.y > 176) p.vy *= -1;
    }
    for (const [i, p] of bodies.entries()) {
      for (let j = 0; j < i; j++) {
        const q = bodies[j];
        const dx = p.x - q.x,
          dy = p.y - q.y;
        const d2 = dx * dx + dy * dy;
        if (d2 >= 40 * 40) continue;
        const normal = (dx * (p.vx - q.vx) + dy * (p.vy - q.vy)) / d2;
        if (normal >= 0) continue;
        p.vx -= dx * normal;
        p.vy -= dy * normal;
        q.vx += dx * normal;
        q.vy += dy * normal;
      }
    }
    for (const [i, p] of bodies.entries()) {
      const last = turns[i].at(-1)!;
      if (last.vx !== p.vx || last.vy !== p.vy)
        turns[i].push({ ...p, time: k / 100 });
    }
  }
  return turns;
}

const before = traceVapor(1, 800);
const after = traceVapor(-1, 455);
const spin = [57, -36, 72, -68, 39.5, -48, 43, 66, -52];

export function gasAt(seconds: number) {
  const time = Math.abs(seconds);
  return (seconds < 0 ? before : after).map((turns, i) => {
    const p = turns.findLast((v) => v.time <= time)!;
    return {
      x: p.x + (time - p.time) * p.vx,
      y: p.y + (time - p.time) * p.vy,
      heading: (Math.atan2(p.vy, p.vx) * 180) / Math.PI,
      angle: vapor[i].angle - spin[i] * seconds,
    };
  });
}

// A schematic cooling path. The gas slows into a small, fluctuating
// network. Nearby molecules are paired with neighboring sites to avoid
// crossing paths. After the close-up, only the selected four remain in view.
export const cluster = [
  { x: -18, y: -18, angle: 38 },
  { x: 18, y: -18, angle: 128 },
  { x: 18, y: 18, angle: 218 },
  { x: -18, y: 18, angle: 308 },
];
export const neighbors = [1, 2, 5, 4];
const sites = [
  { i: 0, x: 142, y: 66, angle: 57 },
  { i: 2, x: 174, y: 77, angle: 38 },
  { i: 5, x: 209, y: 77, angle: 128 },
  { i: 6, x: 136, y: 100, angle: 50 },
  { i: 3, x: 172, y: 112, angle: 308 },
  { i: 1, x: 207, y: 110, angle: 218 },
  { i: 7, x: 141, y: 136, angle: 224 },
  { i: 4, x: 176, y: 147, angle: 309 },
  { i: 8, x: 211, y: 143, angle: -90 },
];

const mix = (a: number, b: number, t: number) => a + (b - a) * t;

export function coolingSample(t: number) {
  const elapsed = Math.min(t, 0.45);
  const time = 14 * (elapsed - 2 * Math.max(0, elapsed - 0.2) ** 2);
  const gas = gasAt(time);
  const zoom = smooth(t, 0.775, 0.98);
  return sites.map((target, i) => {
    const p = gas[target.i];
    const n = neighbors.indexOf(i);
    const settle = smooth(
      t,
      0.38,
      n < 0 ? 0.71 + 0.008 * (i % 3) : 0.56 + 0.009 * n,
    );
    const phase = i * 2.31;
    const dx = 1.7 * Math.sin(t * 32 + phase);
    const dy = 1.7 * Math.cos(t * 28 + phase);
    const angle =
      target.angle + 360 * Math.round((p.angle - target.angle) / 360);
    const focus = cluster[n];
    return {
      x: mix(
        mix(p.x, target.x + dx, settle),
        focus ? 226 + focus.x : p.x * 2 - 180,
        zoom,
      ),
      y: mix(
        mix(p.y, target.y + dy, settle),
        focus ? 98 + focus.y : p.y * 2 - 98,
        zoom,
      ),
      angle: mix(
        mix(p.angle, angle + 10 * Math.sin(t * 36 + phase), settle),
        focus ? angle : p.angle,
        zoom,
      ),
      heading: p.heading,
    };
  });
}
