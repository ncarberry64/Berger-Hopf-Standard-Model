import {
  encounterCentre,
  encounters,
  generator,
  markerRadius,
  material,
  materialAt,
  ramp,
  remnantAt,
  remnants,
  tau,
  type Point,
} from './quiet-halo';

export type View = 'Tour' | 'Edge-on' | 'Overhead';
type Context = CanvasRenderingContext2D;

// Orthographic observer. The stellar plane, stars, trajectories, and moving
// merger centre all use the same camera transform.
function camera(w: number, h: number, t: number, view: View) {
  const yaw = t * 0.044 - 1.42;
  const close = view === 'Tour' ? ramp(32, 36, t) * ramp(46.8, 42.6, t) : 0;
  const open = 1 - ramp(2, 14, t);
  const pitch =
    view === 'Overhead'
      ? Math.PI / 2
      : view === 'Edge-on'
        ? 0.055
        : 0.31 + 0.36 * open + 0.155 * Math.cos(0.27 * t) + 0.22 * close;
  const framing = view === 'Tour' ? 0.52 + open * 0.17 : 0.44;
  const scale = Math.min(w * 0.48, h * framing) * (1 + close * 3.8);
  const sin = Math.sin(yaw),
    cos = Math.cos(yaw);
  const up = Math.cos(pitch),
    side = Math.sin(pitch);
  const roll = view === 'Tour' ? -0.145 + 0.035 * Math.sin(t * 0.24) : 0;
  const centre = encounterCentre(t);
  function project({ x, y, z }: Point) {
    const along = x * cos - y * sin;
    const across = x * sin + y * cos;
    return {
      x: along * scale,
      y: (across * side - z * up) * scale,
      depth: across * up + z * side,
    };
  }
  const origin = project(centre);
  return {
    yaw,
    up,
    side,
    scale,
    close,
    roll,
    project,
    x: -origin.x * close,
    y: -origin.y * close,
  };
}

const random = generator(28313);
const field = Array.from({ length: 1000 }, () => ({
  x: random() - 0.5,
  y: random() - 0.5,
  strength: random() ** 5,
}));
const stars = Array.from({ length: 2400 }, (_, i) => {
  const core = i < 700;
  const radius = core
    ? 0.27 * random() ** 1.5
    : 0.05 + 0.9 * Math.sqrt(random());
  return {
    radius,
    angle: core
      ? random() * tau
      : (i % 2) * Math.PI +
        3.9 * Math.log(radius + 0.16) +
        (random() - 0.5) * 2,
    z: (random() + random() + random() - 1.5) * (core ? 0.18 : 0.052),
    size: 0.35 + random() ** 7 * 1.4,
    speed: 0.061 + 0.024 / (radius + 0.15),
    colour:
      core || i % 5 === 0 ? '#ffe0ba' : i % 9 === 0 ? '#ff99b3' : '#cce6ff',
  };
});

function glow(
  ctx: Context,
  x: number,
  y: number,
  r: number,
  colour: string,
  alpha: number,
) {
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, colour);
  g.addColorStop(0.24, colour + '67');
  g.addColorStop(1, colour + '00');
  ctx.fillStyle = g;
  ctx.globalAlpha = alpha;
  ctx.fillRect(x - r, y - r, 2 * r, 2 * r);
}

function disk(
  ctx: Context,
  map: HTMLImageElement,
  cam: ReturnType<typeof camera>,
  t: number,
) {
  const { scale, close } = cam;
  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  glow(ctx, 0, 0, scale * 1.35, '#4877ba', 0.28);
  ctx.save();
  ctx.scale(scale, scale * cam.side);
  ctx.rotate(cam.yaw + t * 0.1);
  if (map.naturalWidth) {
    ctx.globalAlpha = 0.89;
    ctx.drawImage(map, -1, -1, 2, 2);
  }
  ctx.restore();
  // The bulge retains its thickness even in the edge-on view.
  ctx.save();
  ctx.scale(1, 0.29 + 0.71 * cam.side);
  glow(ctx, 0, 0, scale * 0.59, '#ffc17e', 0.74);
  glow(ctx, 0, 0, scale * 0.26, '#ffe2ad', 0.95);
  ctx.restore();
  glow(ctx, 0, 0, scale * 0.125, '#fff0cb', 0.92);
  for (const s of stars) {
    const angle = s.angle + t * s.speed;
    const p = cam.project({
      x: s.radius * Math.cos(angle),
      y: s.radius * Math.sin(angle),
      z: s.z,
    });
    const size = s.size * (1 + close * 0.65);
    ctx.fillStyle = s.colour;
    ctx.globalAlpha = Math.min(0.93, 0.22 + s.size * 0.36);
    ctx.fillRect(p.x, p.y, size, size);
    if (s.size > 1.52) glow(ctx, p.x, p.y, size * 4, s.colour, 0.36);
  }
  ctx.restore();
}

function marker(
  ctx: Context,
  x: number,
  y: number,
  r: number,
  colour: string,
  alpha: number,
) {
  // Rings are identification marks. The quiet centre stays black.
  ctx.save();
  ctx.translate(x, y);
  glow(ctx, 0, 0, r * 2.75, colour, 0.47 * alpha);
  ctx.globalAlpha = alpha;
  ctx.fillStyle = '#010207';
  ctx.beginPath();
  ctx.arc(0, 0, r, 0, tau);
  ctx.fill();
  const rim = ctx.createLinearGradient(-r, -r, r, r);
  rim.addColorStop(0, '#fff');
  rim.addColorStop(0.36, colour);
  rim.addColorStop(0.69, colour + '82');
  rim.addColorStop(1, colour);
  ctx.strokeStyle = rim;
  ctx.lineWidth = Math.max(1.1, r * 0.19);
  ctx.stroke();
  if (r > 6) {
    ctx.beginPath();
    ctx.ellipse(0, 0, 1.26 * r, 1.08 * r, -0.45, 3.2, 5.75);
    ctx.lineWidth = 0.75;
    ctx.stroke();
  }
  ctx.restore();
}

type Projected = ReturnType<ReturnType<typeof camera>['project']>;
function trail(
  ctx: Context,
  at: (s: number) => Projected,
  start: number,
  end: number,
  colour: string,
  width: number,
  alpha: number,
  steps = 12,
) {
  if (end <= start) return;
  const from = at(start),
    to = at(end);
  const g = ctx.createLinearGradient(from.x, from.y, to.x, to.y);
  g.addColorStop(0, colour + '00');
  g.addColorStop(1, colour);
  ctx.globalAlpha = alpha;
  ctx.lineWidth = width;
  ctx.strokeStyle = g;
  ctx.beginPath();
  ctx.moveTo(from.x, from.y);
  for (let i = 1; i <= steps; i++) {
    const p = at(start + ((end - start) * i) / steps);
    ctx.lineTo(p.x, p.y);
  }
  ctx.stroke();
}

export function paintHalo(
  ctx: Context,
  map: HTMLImageElement,
  w: number,
  h: number,
  t: number,
  view: View,
) {
  const cam = camera(w, h, t, view);
  const { close, project, scale } = cam;
  ctx.save();
  ctx.fillStyle = '#030610';
  ctx.fillRect(0, 0, w, h);
  ctx.translate(w / 2, h / 2);
  ctx.save();
  for (const star of field) {
    const x = star.x * w,
      y = star.y * h;
    const a = star.strength;
    ctx.globalAlpha = 0.24 + 0.65 * a;
    ctx.fillStyle = '#c4dbff';
    ctx.fillRect(x, y, 0.64 + a, 0.64 + a);
    if (a > 0.915) glow(ctx, x, y, 3 + 3 * a, '#96c9ff', 0.36);
  }
  ctx.restore();
  ctx.globalAlpha = 1;
  ctx.rotate(cam.roll);
  ctx.translate(cam.x, cam.y);
  const objects = remnants
    .flatMap((body, i) => {
      const r = markerRadius(body, t);
      if (t < body.born || !r) return [];
      const featured = i < 3;
      const pos = remnantAt(body, t);
      const p = project(pos);
      const colour = body.older ? '#ffc374' : '#7decff';
      const size =
        r *
        Math.min(1.3, Math.max(0.76, Math.min(w, h) / 365)) *
        (1 + 0.16 * p.depth) *
        (1 + close * (featured ? 2.75 : 0.5));
      const alpha =
        (0.78 + 0.22 * ramp(-0.7, 0.55, p.depth)) *
        (featured ? 1 : 1 - close * 0.8) *
        ramp(body.born, body.born + 0.42, t);
      return [{ body, p, size, colour, alpha, featured, behind: pos.z < 0 }];
    })
    .sort((a, b) => a.p.depth - b.p.depth);

  // Project the far side first so markers pass behind the luminous disk.
  for (const behind of [true, false]) {
    ctx.globalAlpha = 1;
    if (!behind) disk(ctx, map, cam, t);
    for (const piece of material) {
      const age = (t - piece.start) / piece.duration;
      if (age <= 0 || age >= 1 || piece.direction < 0 !== behind) continue;
      const at = (s: number) => project(materialAt(piece, s));
      const p = at(t);
      const colour = piece.escapes ? '#ff8f9e' : '#fff1c0';
      const alpha = ramp(0, 0.05, age) * ramp(1, 0.88, age);
      trail(
        ctx,
        at,
        Math.max(piece.start, t - 1.35),
        t,
        colour,
        1.15,
        0.75 * alpha,
      );
      glow(ctx, p.x, p.y, 7, colour, alpha);
      ctx.fillStyle = colour;
      ctx.globalAlpha = alpha;
      ctx.beginPath();
      ctx.arc(p.x, p.y, 1.7, 0, tau);
      ctx.fill();
    }
    for (const o of objects) {
      if (o.behind !== behind) continue;
      const { body, featured, alpha, colour } = o;
      const span = featured ? 3.5 - 3.1 * close : body.older ? 2.45 : 1.3;
      trail(
        ctx,
        (s) => project(remnantAt(body, s)),
        Math.max(body.born, t - span),
        t,
        colour,
        featured ? 1.45 : 0.95,
        alpha * (featured ? 0.85 : 0.55),
        featured ? 30 : 12,
      );
    }
    for (const o of objects) {
      if (o.behind !== behind) continue;
      const { p, body, size, colour, alpha } = o;
      if (t < body.born + 0.85)
        glow(ctx, p.x, p.y, 14, colour, ramp(0.85, 0, t - body.born));
      marker(ctx, p.x, p.y, size, colour, alpha);
    }
  }
  // Two fading wavefronts mark each coalescence without an accretion flare.
  for (const when of encounters) {
    const p = project(encounterCentre(when));
    for (const delay of [0, 0.14]) {
      const dt = t - when - delay;
      if (dt <= 0 || dt >= 1.4) continue;
      ctx.strokeStyle = '#ffe5be';
      ctx.globalAlpha = 0.8 * (1 - dt / 1.4) ** 2;
      ctx.lineWidth = 1.7;
      ctx.beginPath();
      ctx.arc(p.x, p.y, scale * (0.022 + dt * 0.235), 0, tau);
      ctx.stroke();
    }
  }
  ctx.restore();
}
