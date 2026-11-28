/** Artist-controlled geometry for a conceptual, surface-coupled bubble cycle.
 * Presentation timing and contact deformation do not solve a field equation.
 */
export const PARTICLE_CYCLE_SECONDS = 36;
/** All authored motion shares this rate, including formation, impact and rupture. */
export const PARTICLE_CYCLE_RATE = 96 / PARTICLE_CYCLE_SECONDS;
export const PARTICLE_SURFACE_Y = 344;
export const particleCyclePhases = (
  [
    {
      name: 'Ripples',
      start: 0,
      end: 10,
      color: '#71e5eb',
      title: 'Ripples converge and reinforce one another.',
      copy: 'Two wave packets cross the surface. Their crests align, building a localized disturbance through constructive interference.',
    },
    {
      name: 'Rogue wave',
      start: 10,
      end: 24,
      color: '#87edec',
      title: 'A rogue crest rises from the interference.',
      copy: 'The overlapping ripples concentrate into a rounded crest. Its thickness gathers upward into the growing cap.',
    },
    {
      name: 'Separation',
      start: 24,
      end: 38,
      color: '#bda7f5',
      title: 'The rounded crest narrows at its base and pinches off.',
      copy: 'The crest gathers into an upright rounded bulb while its base narrows. The neck closes at the surface and the bubble continues to ride it.',
    },
    {
      name: 'Pilot waves',
      start: 38,
      end: 54,
      color: '#ffbc77',
      title: 'A bubble rides the surface with its pilot waves.',
      copy: 'Waves pass through and around the bubble. Its contact makes a moving dimple and wake in the surface; a second bubble approaches along the same surface.',
    },
    {
      name: 'Collision',
      start: 54,
      end: 68,
      color: '#ff9c91',
      title: 'Two bubbles meet, deform and recoil.',
      copy: 'The bubbles press together and briefly recoil. A spreading ripple follows the impact, and three daughters separate along the same surface.',
    },
    {
      name: 'Daughters',
      start: 68,
      end: 84,
      color: '#d2adff',
      title: 'Unstable daughters spread along the surface.',
      copy: 'Three rounded daughter bubbles slide apart, each maintaining contact with the ripples. Their membranes wobble independently before beginning to flatten and rupture.',
    },
    {
      name: 'Return',
      start: 84,
      end: 96,
      color: '#71e5eb',
      title: 'The daughters pop directly into surface ripples.',
      copy: 'Each daughter flattens and pops at its contact patch. Spreading ripples depict the proposed return of residual inertia to the surface, completing the cycle.',
    },
  ] as const
).map((phase) => ({
  ...phase,
  start: phase.start / PARTICLE_CYCLE_RATE,
  end: phase.end / PARTICLE_CYCLE_RATE,
}));

export const cycleClamp = (value: number) => Math.max(0, Math.min(1, value));
/** C2 easing: zero velocity and acceleration at both ends. */
export function cycleSmooth(value: number) {
  const t = cycleClamp(value);
  return t * t * t * (t * (t * 6 - 15) + 10);
}
export function cycleTime(seconds: number) {
  const remainder = seconds % PARTICLE_CYCLE_SECONDS;
  return remainder < 0 ? remainder + PARTICLE_CYCLE_SECONDS : remainder;
}

/** The lower pole stays a stable contact point while the upper membrane wobbles. */
function bubblePoints(
  radius: number,
  wobble: number,
  time: number,
  seed: number,
  squeeze: number,
) {
  return Array.from({ length: 48 }, (_, index) => {
    const angle = (index / 48) * Math.PI * 2;
    const lowerWeight = (1 - Math.sin(angle)) * 0.5;
    const distortion =
      1 +
      wobble *
        lowerWeight *
        (Math.sin(angle * 3 + time * (0.9 + seed * 0.08) + seed * 2) +
          0.42 * Math.cos(angle * 5 - time * 0.65 + seed));
    return {
      x: Math.cos(angle) * radius * distortion * (1 - squeeze),
      y: Math.sin(angle) * radius * distortion * (1 + squeeze * 0.75),
    };
  });
}

export function bubbleBottomExtent(
  radius: number,
  _wobble = 0,
  _time = 0,
  _seed = 0,
  squeeze = 0,
) {
  return radius * (1 + squeeze * 0.75);
}

/** Smooth closed cubic membrane, shared by shading and refracted-field clipping. */
export function bubbleOutline(
  radius: number,
  wobble: number,
  time: number,
  seed = 0,
  squeeze = 0,
) {
  const points = bubblePoints(radius, wobble, time, seed, squeeze);
  return closedCubic(points);
}

function closedCubic(points: { x: number; y: number }[]) {
  const fmt = (value: number) => value.toFixed(3);
  let path = 'M' + fmt(points[0].x) + ' ' + fmt(points[0].y);
  for (let i = 0; i < points.length; i++) {
    const p0 = points[(i + points.length - 1) % points.length];
    const p1 = points[i];
    const p2 = points[(i + 1) % points.length];
    const p3 = points[(i + 2) % points.length];
    path +=
      ' C' +
      fmt(p1.x + (p2.x - p0.x) / 6) +
      ' ' +
      fmt(p1.y + (p2.y - p0.y) / 6) +
      ' ' +
      fmt(p2.x - (p3.x - p1.x) / 6) +
      ' ' +
      fmt(p2.y - (p3.y - p1.y) / 6) +
      ' ' +
      fmt(p2.x) +
      ' ' +
      fmt(p2.y);
  }
  return path + 'Z';
}

type ContactBody = {
  x: number;
  y: number;
  r: number;
  opacity: number;
  squeeze: number;
  wobble: number;
  seed: number;
  surfaceY: number;
  contactY: number;
  contactWidth: number;
  contactDepth: number;
  collapseProgress: number;
  surfaceCoupling: number;
};
function body(
  x: number,
  r: number,
  opacity: number,
  seed: number,
  surfaceY = PARTICLE_SURFACE_Y,
): ContactBody {
  return {
    x,
    y: 0,
    r,
    opacity,
    squeeze: 0,
    wobble: 0.01,
    seed,
    surfaceY,
    contactY: surfaceY,
    contactWidth: r * 0.64,
    contactDepth: r * 0.065,
    collapseProgress: 0,
    surfaceCoupling: 1,
  };
}

export function particleCycleFrame(seconds: number) {
  const elapsed = cycleTime(seconds);
  // Choreography uses one shared authored clock; the public scrubber uses seconds.
  const t = elapsed * PARTICLE_CYCLE_RATE;
  const motionTime = t * 0.5;
  const phaseIndex = particleCyclePhases.findIndex(
    (phase) => elapsed < phase.end,
  );
  const detach = cycleSmooth((t - 24) / 10);
  const travel = cycleSmooth((t - 38) / 16);
  const collision = cycleSmooth((t - 54) / 6);
  const impact = cycleSmooth((t - 57) / 2);
  const recoil = 6 * Math.sin(Math.PI * cycleSmooth((t - 59) / 5));
  // The outside daughters inherit the two colliding silhouettes. The short
  // crossfade is between coincident bodies, not an extra merged bubble.
  const daughterHandoff = cycleSmooth((t - 67.5) / 0.5);
  const fadeParent = 1 - daughterHandoff;
  const parent = body(
    300 + 225 * travel + 16 * collision - recoil,
    48 + 8 * detach,
    cycleSmooth((t - 22.8) / 4.2) * fadeParent,
    0,
  );
  parent.surfaceCoupling = detach;
  parent.wobble = 0.01 * cycleSmooth((t - 38) / 6);
  parent.squeeze = impact * 0.14 * (1 - cycleSmooth((t - 62) / 5));
  const incoming = body(
    1030 - 404 * cycleSmooth((t - 47) / 13) + recoil,
    48,
    cycleSmooth((t - 47) / 2.5) * fadeParent,
    2,
  );
  incoming.squeeze = parent.squeeze;
  const daughterSpread = cycleSmooth((t - 68) / 11);
  const daughters = [
    { dx: -174, radius: 36, popAt: 81.5, color: '#71e5eb' },
    { dx: 0, radius: 41, popAt: 86, color: '#bda7f5' },
    { dx: 196, radius: 34, popAt: 90, color: '#ffbc77' },
  ].map((daughter, index) => {
    const collapseProgress = cycleSmooth((t - daughter.popAt) / 3.2);
    const pop = cycleSmooth((t - daughter.popAt - 1.15) / 2.05);
    const ringAge = Math.max(0, t - daughter.popAt - 1.15);
    const source = index === 0 ? parent : incoming;
    const startX = index === 1 ? 584 : source.x;
    const startRadius = index === 1 ? 0 : source.r;
    const emergence = index === 1 ? cycleSmooth((t - 68) / 3) : daughterHandoff;
    const d = body(
      startX * (1 - daughterSpread) + (584 + daughter.dx) * daughterSpread,
      (startRadius * (1 - daughterSpread) + daughter.radius * daughterSpread) *
        (1 - 0.55 * collapseProgress),
      emergence * (1 - pop),
      index === 1 ? 4 : source.seed,
    );
    d.wobble =
      (0.01 + 0.022 * cycleSmooth((t - 73) / 7)) * (1 - collapseProgress);
    d.squeeze = -0.58 * collapseProgress;
    d.collapseProgress = collapseProgress;
    d.contactWidth = d.r * (0.64 + 0.5 * collapseProgress);
    return {
      ...d,
      ...daughter,
      popAt: daughter.popAt / PARTICLE_CYCLE_RATE,
      pop,
      returnProgress: collapseProgress,
      ruptureOpacity:
        cycleSmooth((t - daughter.popAt - 1.05) / 0.8) *
        (1 - cycleSmooth((t - daughter.popAt - 2.1) / 2)),
      returnOpacity:
        cycleSmooth((t - daughter.popAt) / 1.2) *
        (1 - cycleSmooth((t - daughter.popAt - 2.5) / 2.2)),
      ringRadius: ringAge * 36,
      ringOpacity:
        cycleSmooth(ringAge / 0.65) *
        Math.exp(-ringAge * 0.12) *
        (1 - cycleSmooth((t - 93) / 3)),
    };
  });
  const merge = 0;
  const mergeBody = body(584, 64, merge, 4);
  const impactAge = Math.max(0, t - 59);
  const frame = {
    t: elapsed,
    choreographyTime: t,
    motionTime,
    phaseIndex,
    phase: particleCyclePhases[phaseIndex],
    detach,
    travel,
    collision,
    crest: cycleSmooth((t - 3) / 21),
    neck: cycleSmooth((t - 23) / 2) * (1 - cycleSmooth((t - 32) / 2)),
    parent,
    incoming,
    daughters,
    merge,
    mergeBody,
    impactRipple: {
      x: 584,
      surfaceY: PARTICLE_SURFACE_Y,
      radius: impactAge * 30,
      opacity:
        cycleSmooth(impactAge / 0.7) *
        Math.exp(-impactAge * 0.12) *
        (1 - cycleSmooth((t - 77) / 7)),
    },
    packets: cycleSmooth(t / 3) * (1 - cycleSmooth((t - 22) / 8)),
    formation: {
      active: t >= 8 && t < 34,
      formed: t >= 34,
      progress: detach,
      visibility: cycleSmooth((t - 8) / 4),
    },
  };
  for (const bubble of [parent, incoming, mergeBody, ...daughters]) {
    bubble.contactY =
      bubble.surfaceY - particleSurfaceHeight(bubble.x, bubble.surfaceY, frame);
    bubble.y =
      bubble.contactY -
      bubbleBottomExtent(
        bubble.r,
        bubble.wobble,
        motionTime,
        bubble.seed,
        bubble.squeeze,
      );
  }
  return frame;
}

/** The same ordered membrane points grow from the actual surface profile.
 * At closure their upper boundary is exactly the traveling bubble boundary.
 * Thickness gathers at the top of the wave while its surface-attached feet
 * narrow. No rotation, lateral curl or separate floating object is introduced.
 */
export function fluidCrestPoints(frame: ReturnType<typeof particleCycleFrame>) {
  const { parent, formation, motionTime, choreographyTime: t } = frame;
  const target = bubblePoints(
    parent.r,
    parent.wobble,
    motionTime,
    parent.seed,
    parent.squeeze,
  );
  const sourceFrame = {
    ...frame,
    crest: t >= 24 ? 1 : frame.crest,
    formation: { ...formation, progress: 0 },
    parent: { ...parent, surfaceCoupling: 0 },
  };
  const capProgress = formation.progress;
  return Array.from({ length: target.length + 1 }, (_, index) => {
    const point = target[(index + 12) % target.length];
    const u = index / target.length;
    const sourceX = 300 + (u - 0.5) * 256;
    const width = 64 - 10 * sourceFrame.crest;
    const edge = Math.exp(-((128 / width) ** 2));
    const mound =
      (Math.exp(-(((sourceX - 300) / width) ** 2)) - edge) / (1 - edge);
    const sourceY =
      PARTICLE_SURFACE_Y -
      particleSurfaceHeight(sourceX, PARTICLE_SURFACE_Y, sourceFrame) -
      92 * sourceFrame.crest * Math.max(0, mound);
    const endpoint = index === 0 || index === target.length;
    const blend = endpoint ? formation.progress : capProgress;
    const x = (sourceX - parent.x) * (1 - blend) + point.x * blend;
    const y = endpoint
      ? PARTICLE_SURFACE_Y -
        particleSurfaceHeight(parent.x + x, PARTICLE_SURFACE_Y, frame) -
        parent.y
      : (sourceY - parent.y) * (1 - blend) + point.y * blend;
    return { x, y };
  });
}

/** An open upper interface, including both coincident lower poles at closure. */
export function fluidCrestUpperPath(
  frame: ReturnType<typeof particleCycleFrame>,
  world = false,
) {
  const points = fluidCrestPoints(frame).map((point) => ({
    x: point.x + (world ? frame.parent.x : 0),
    y: point.y + (world ? frame.parent.y : 0),
  }));
  const fmt = (value: number) => value.toFixed(3);
  let path = `M${fmt(points[0].x)} ${fmt(points[0].y)}`;
  for (let i = 0; i < points.length - 1; i++) {
    const p1 = points[i],
      p2 = points[i + 1];
    const p0 = i
      ? points[i - 1]
      : {
          x:
            (2 * p1.x - p2.x) * (1 - frame.formation.progress) +
            points.at(-2)!.x * frame.formation.progress,
          y:
            (2 * p1.y - p2.y) * (1 - frame.formation.progress) +
            points.at(-2)!.y * frame.formation.progress,
        };
    const p3 =
      i + 2 < points.length
        ? points[i + 2]
        : {
            x:
              (2 * p2.x - p1.x) * (1 - frame.formation.progress) +
              points[1].x * frame.formation.progress,
            y:
              (2 * p2.y - p1.y) * (1 - frame.formation.progress) +
              points[1].y * frame.formation.progress,
          };
    path += ` C${fmt(p1.x + (p2.x - p0.x) / 6)} ${fmt(p1.y + (p2.y - p0.y) / 6)} ${fmt(p2.x - (p3.x - p1.x) / 6)} ${fmt(p2.y - (p3.y - p1.y) / 6)} ${fmt(p2.x)} ${fmt(p2.y)}`;
  }
  return path;
}

export function fluidCrestOutline(
  frame: ReturnType<typeof particleCycleFrame>,
) {
  if (frame.formation.progress >= 1)
    return bubbleOutline(
      frame.parent.r,
      frame.parent.wobble,
      frame.motionTime,
      frame.parent.seed,
      frame.parent.squeeze,
    );
  return fluidCrestUpperPath(frame) + 'Z';
}

/** Ambient water plane with contact dimples, wakes and smooth spreading ripples.
 * The gathering wave is drawn once by fluidCrestPoints, not as a second mound
 * underneath the body; its feet sample this same supporting water plane.
 */
export function particleSurfaceHeight(
  x: number,
  baseY: number,
  seconds: number | ReturnType<typeof particleCycleFrame>,
): number {
  const f = typeof seconds === 'number' ? particleCycleFrame(seconds) : seconds;
  const phase = (f.t / PARTICLE_CYCLE_SECONDS) * Math.PI * 2;
  const depth = Math.exp(-(((baseY - PARTICLE_SURFACE_Y) / 47) ** 2));
  const baseline =
    Math.sin(x * 0.032 + baseY * 0.045 - phase * 9) * 1.8 +
    Math.cos(x * 0.019 - baseY * 0.054 + phase * 5) * 1.1;
  const approach = cycleSmooth(f.choreographyTime / 20);
  const packets =
    [95 + 205 * approach, 850 - 550 * approach].reduce(
      (sum, center) =>
        sum +
        Math.exp(-(((x - center) / 98) ** 2)) * Math.cos((x - center) * 0.055),
      0,
    ) *
    7 *
    f.packets *
    depth;
  const contacts = [f.parent, f.incoming, f.mergeBody, ...f.daughters].reduce(
    (sum, bubble) => {
      const dx = (x - bubble.x) / Math.max(12, bubble.r);
      const rowDepth = Math.exp(-(((baseY - bubble.surfaceY) / 22) ** 2));
      const dimple = -bubble.contactDepth * Math.exp(-dx * dx * 3.2);
      const raisedRim =
        bubble.contactDepth *
        0.42 *
        Math.exp(-((Math.abs(dx) - 0.9) ** 2) * 12);
      const wake =
        Math.sin((x - bubble.x) * 0.07 - f.motionTime * 1.35 + bubble.seed) *
        Math.exp(-dx * dx * 0.14) *
        1.5;
      return (
        sum +
        (dimple + raisedRim + wake) *
          bubble.opacity *
          bubble.surfaceCoupling *
          rowDepth
      );
    },
    0,
  );
  const returning = f.daughters.reduce((sum, daughter) => {
    const distance = Math.hypot(
      x - daughter.x,
      (baseY - daughter.surfaceY) * 2.5,
    );
    return (
      sum +
      Math.exp(-(((distance - daughter.ringRadius) / 42) ** 2)) *
        Math.cos((distance - daughter.ringRadius) * 0.07) *
        8 *
        daughter.ringOpacity
    );
  }, 0);
  const impactDistance = Math.hypot(
    x - f.impactRipple.x,
    (baseY - f.impactRipple.surfaceY) * 2.5,
  );
  const impact =
    Math.exp(-(((impactDistance - f.impactRipple.radius) / 48) ** 2)) *
    Math.cos((impactDistance - f.impactRipple.radius) * 0.07) *
    9 *
    f.impactRipple.opacity;
  return baseline + packets + contacts + returning + impact;
}
