import { hopfPoint } from './berger-hopf.ts';

type Point = { x: number; y: number; z: number };
type Rim = Point[];
export type SpherePose = { yaw: number; pitch: number; separation: number };
const tau = Math.PI * 2;
const camera = 15;

function circle(count: number, sample: (t: number) => Point) {
  return Array.from({ length: count + 1 }, (_, i) => sample((tau * i) / count));
}

// Sample two nested bundles on the same S³ as Exhibit 03. Stereographic
// projection gives linked 3D circles. All undergo one rigid tilt and scale.
function bundle(eta: number, count: number, ink: string) {
  const tilt = 0.93;
  return Array.from({ length: count }, (_, i) => ({
    ink,
    bold: i % 4 === 0,
    path: circle(96, (t) => {
      const [x, y, z, w] = hopfPoint(eta, (tau * i) / count, t);
      const k = 0.46 / (1 - w);
      return {
        x: k * x,
        y: k * (z * Math.cos(tilt) - y * Math.sin(tilt)),
        z: k * (y * Math.cos(tilt) + z * Math.sin(tilt)),
      };
    }),
  }));
}

const fibers = [...bundle(0.58, 20, '#79dffb'), ...bundle(0.35, 12, '#ffbc77')];
const orbit = circle(96, (t) => ({ x: Math.cos(t), y: 0, z: Math.sin(t) }));

// The atlas planes are an explanatory overlay. Their heights and the zoom
// that keeps them in frame have no physical scale in the BHSM proposal.
export function sphereView(width: number, height: number, pose: SpherePose) {
  const { yaw, pitch, separation: s } = pose;
  const layers = Array.from({ length: 9 }, (_, i) => {
    const h = (i - 4) * 0.215;
    return { y: h * (1 + 0.8 * s), r: Math.sqrt(1 - h * h) };
  });
  const bound = Math.hypot(layers[0].y, layers[0].r);
  const radius = 0.46 * Math.min(width, height);
  const zoom = (radius * Math.sqrt(1 - (bound / camera) ** 2)) / bound;
  const angle = pitch - 0.1 * s;
  const c = Math.cos(yaw),
    d = Math.sin(yaw),
    a = Math.cos(angle),
    b = Math.sin(angle);
  const project = (x: number, y: number, z: number): Point => {
    const u = x * c - z * d;
    const v = x * d + z * c;
    const depth = y * b + v * a;
    const k = zoom / (1 - depth / camera);
    return {
      x: width / 2 + u * k,
      y: height / 2 - (y * a - v * b) * k,
      z: depth,
    };
  };
  const ring = (x: number, y: number, z: number, r: number) =>
    orbit.map((p) => project(x + p.x * r, y, z + p.z * r));
  const rims = layers.map(({ y, r }) => ring(0, y, 0, r));
  return { layers, project, ring, rims, zoom, radius };
}

// Pick a colored rim rather than inferring the level from screen height,
// which changes as the visitor tilts the view. Favor the front on ties.
export function pickRim(rims: Rim[], x: number, y: number, separated = false) {
  let best = Infinity,
    level = -1;
  for (const [i, rim] of rims.entries()) {
    // A visitor may also tap the picture in the middle of an open plate.
    // Use the actual projected shape so this works from below as well.
    let inside = false;
    let previous = rim[0];
    for (const p of rim) {
      if (
        separated &&
        p.y > y !== previous.y > y &&
        x < p.x + ((previous.x - p.x) * (y - p.y)) / (previous.y - p.y)
      )
        inside = !inside;
      previous = p;
      const distance = (p.x - x) ** 2 + (p.y - y) ** 2;
      if (distance <= 14 * 14 && distance - 8 * p.z < best) {
        best = distance - 8 * p.z;
        level = i;
      }
    }
    if (inside) {
      const a = rim[0],
        b = rim[(rim.length - 1) / 2];
      const score =
        0.22 * ((a.x + b.x) / 2 - x) ** 2 + ((a.y + b.y) / 2 - y) ** 2;
      if (score < best) {
        best = score;
        level = i;
      }
    }
  }
  return level;
}

type Context = CanvasRenderingContext2D;

function stroke(
  ctx: Context,
  path: Point[],
  ink: string,
  alpha: number,
  width: number,
) {
  ctx.globalAlpha = alpha;
  ctx.strokeStyle = ink;
  ctx.lineWidth = width;
  ctx.beginPath();
  ctx.moveTo(path[0].x, path[0].y);
  for (let i = 1; i < path.length; i++) ctx.lineTo(path[i].x, path[i].y);
  ctx.stroke();
}

function dot(ctx: Context, p: Point, r: number, ink: string, alpha: number) {
  ctx.globalAlpha = alpha;
  ctx.fillStyle = ink;
  ctx.beginPath();
  ctx.arc(p.x, p.y, r, 0, tau);
  ctx.fill();
}

function light(ctx: Context, p: Point, r: number, ink: string, alpha: number) {
  const g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, r);
  g.addColorStop(0, ink);
  g.addColorStop(0.28, ink + '80');
  g.addColorStop(1, ink + '00');
  ctx.globalAlpha = alpha;
  ctx.fillStyle = g;
  ctx.fillRect(p.x - r, p.y - r, r * 2, r * 2);
}

const stars = Array.from({ length: 156 }, (_, i) => ({
  x: (i * 0.754877666) % 1,
  y: (i * 0.569840291) % 1,
  z: i % 13,
}));

export function drawHypersphere(
  ctx: Context,
  width: number,
  height: number,
  pose: SpherePose,
  layers: readonly { color: string }[],
  focus: number,
) {
  const {
    layers: plates,
    project,
    ring,
    rims,
    zoom,
    radius,
  } = sphereView(width, height, pose);
  const s = pose.separation;
  const center = project(0, 0, 0);
  ctx.clearRect(0, 0, width, height);
  ctx.save();
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.fillStyle = '#050d18';
  ctx.fillRect(0, 0, width, height);
  light(ctx, center, radius * 1.72, '#143c57', 0.86);
  for (const p of stars)
    dot(
      ctx,
      { x: p.x * width, y: p.y * height, z: 0 },
      0.35 + 0.045 * p.z,
      '#c6eeff',
      0.14 + p.z * 0.032,
    );

  // A faint reference sphere behind the fiber bundle disappears when the
  // diagram opens. The bands, fibers and small diagrams share one camera.
  const shell = ctx.createRadialGradient(
    center.x,
    center.y,
    0,
    center.x,
    center.y,
    radius,
  );
  shell.addColorStop(0, '#10263720');
  shell.addColorStop(0.76, '#1c537748');
  shell.addColorStop(0.96, '#468bad66');
  shell.addColorStop(1, '#99deffbd');
  ctx.globalAlpha = (1 - s) ** 4;
  ctx.fillStyle = shell;
  ctx.beginPath();
  ctx.arc(center.x, center.y, radius, 0, tau);
  ctx.fill();

  // Painter's order on short 3D arcs preserves the over/under crossings.
  const pieces: { z: number; draw: () => void }[] = [];
  const trace = (
    path: Point[],
    ink: string,
    opacity: number,
    width: number,
    glow: boolean,
  ) => {
    for (let i = 0; i < 96; i += 6) {
      const arc = path.slice(i, i + 7);
      const z = path[i + 3].z;
      const luma = Math.max(0.16, Math.min(1, 0.65 + z * 0.49));
      pieces.push({
        z,
        draw() {
          if (glow) stroke(ctx, arc, ink, luma * opacity * 0.13, width * 4);
          stroke(ctx, arc, ink, luma * opacity, width * (0.74 + luma * 0.36));
        },
      });
    }
  };
  const coreY = plates[0].y * s;
  const size = 1 - 0.74 * s;
  const core = project(0, coreY, 0);
  const glow = zoom * size;
  light(ctx, core, glow * 0.64, '#ea772f', 0.47);
  pieces.push({
    z: core.z,
    draw() {
      light(ctx, core, glow * 0.36, '#ffad50', 0.8);
      light(ctx, core, glow * 0.14, '#ffe7a9', 1);
      dot(ctx, core, Math.max(2, 0.052 * glow), '#fff8dd', 1);
    },
  });
  for (const { path, ink, bold } of fibers) {
    const points = path.map((p) =>
      project(size * p.x, coreY + size * p.y, size * p.z),
    );
    trace(
      points,
      ink,
      bold ? 0.99 : 0.68,
      (bold ? 1.85 : 1) * (1 - 0.55 * s),
      bold,
    );
  }
  for (const [i, edge] of rims.entries()) {
    const { color } = layers[i];
    const { y, r } = plates[i];
    const selected = focus === i;
    const mid = project(0, y, 0);
    const opacity = selected ? 1 : focus >= 0 ? 0.48 : 0.84;
    pieces.push({
      z: mid.z - 0.05,
      draw() {
        ctx.globalAlpha = (selected ? 0.13 : 0.015) + 0.1 * s;
        ctx.beginPath();
        ctx.moveTo(edge[0].x, edge[0].y);
        for (const p of edge) ctx.lineTo(p.x, p.y);
        ctx.fillStyle = color;
        ctx.fill();
      },
    });
    trace(edge, color, opacity, selected ? 3.1 : 1.55, true);
    const marker = project(r * Math.cos(i * 2.4), y, r * Math.sin(i * 2.4));
    pieces.push({
      z: marker.z + 0.01,
      draw() {
        light(ctx, marker, selected ? 18 : 10, color, opacity);
        dot(ctx, marker, selected ? 4 : 2.5, '#fffdf4', opacity);
      },
    });
    if (i > 0 && s > 0)
      pieces.push({
        z: mid.z,
        draw() {
          diagram(i, y, r, color);
        },
      });
  }

  function diagram(level: number, y: number, r: number, color: string) {
    const fade = s * s * (3 - 2 * s);
    const at = (x: number, z: number) => project(r * x, y, r * z);
    function bead(p: Point, ink: string = color, a = 2.5) {
      light(ctx, p, a * 3.3, ink, 0.54 * fade);
      dot(ctx, p, a, ink, fade);
    }
    const line = (points: Point[], ink = color) =>
      stroke(ctx, points, ink, 0.7 * fade, 1.1);
    switch (level) {
      case 1: // Wavefronts
        for (const x of [-0.17, 0.17])
          for (let n = 1; n <= 5; n++) line(ring(r * x, y, 0, r * 0.13 * n));
        for (let n = 0; n < 8; n++)
          bead(
            at(0.51 * Math.cos(n * 2.4), 0.51 * Math.sin(n * 2.4)),
            '#ffcb80',
            1.6,
          );
        break;
      case 2: // Three families
        for (const [j, ink] of ['#71e5eb', '#ffbc77', '#d1b8ff'].entries()) {
          const a = (j * tau) / 3;
          for (let n = 0; n < 4; n++)
            bead(
              at(
                0.5 * Math.cos(a) + 0.11 * Math.cos((n * tau) / 4),
                0.5 * Math.sin(a) + 0.11 * Math.sin((n * tau) / 4),
              ),
              ink,
            );
        }
        break;
      case 3: // Shell and nucleus
        line(ring(0, y, 0, r * 0.57));
        bead(at(0, 0), color, 4);
        bead(at(0.57, 0), '#e6f6ff');
        break;
      case 4: // Bonds
        for (let n = 0; n < 3; n++) {
          const p = at(
            0.52 * Math.cos((n * tau) / 3),
            0.52 * Math.sin((n * tau) / 3),
          );
          line([at(0, 0), p]);
          bead(p);
        }
        bead(at(0, 0), '#fffdf6', 4);
        break;
      case 5: // Dispersed molecules
      case 6: // Cluster and incoming molecule
        for (let n = 0; n < 5; n++) {
          const spacing = level === 5 ? 0.56 : n === 0 ? 0.76 : 0.26;
          const x = spacing * Math.cos((n * tau) / 5),
            z = spacing * Math.sin((n * tau) / 5);
          bead(at(x - 0.055, z + 0.06), '#edf7ff', 1.7);
          bead(at(x + 0.055, z + 0.06), '#edf7ff', 1.7);
          bead(at(x, z), '#ff968a', 2.7);
        }
        break;
      case 7: // Orbits
        line(ring(0, y, 0, r * 0.39));
        line(ring(0, y, 0, r * 0.77));
        bead(at(0, 0), color, 5);
        bead(at(0.39, 0), '#96dfb1');
        bead(at(-0.62, 0.456), '#a7baff', 3.7);
        break;
      case 8: // Black holes
        for (let n = 0; n < 3; n++) {
          const x = 0.52 * Math.cos((n * tau) / 3),
            z = 0.52 * Math.sin((n * tau) / 3),
            p = at(x, z);
          const rad = r * zoom * 0.14;
          light(ctx, p, rad * 2.8, '#ff9b37', 0.74 * fade);
          dot(ctx, p, rad, '#ffca84', fade);
          dot(ctx, p, rad * 0.82, '#010308', fade);
          line(ring(x * r, y, z * r, 0.24 * r), '#ffe2b1');
        }
    }
  }
  pieces.sort((a, b) => a.z - b.z);
  for (const part of pieces) part.draw();
  ctx.restore();
  return rims;
}
