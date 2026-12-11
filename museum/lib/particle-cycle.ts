import { collisionEvent, collisionProductPoint } from './particle-collision.ts';

/** Artist-controlled geometry for a conceptual, surface-coupled bubble cycle.
 * Presentation timing and contact deformation do not solve a field equation.
 */
export const PARTICLE_CYCLE_SECONDS = 21;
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
      copy: 'The crest gathers into an upright bulb on a thin neck. The neck snaps, the cap briefly lifts free, and a recoil ripple spreads as the electron envelope settles onto its pilot waves.',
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
      title: 'The electron and positron meet at one interaction point.',
      copy: 'The newborn electron enters the existing electron–positron demonstration. Its two incoming envelopes compress and rupture; surface ripples visualize the proposed release of energy as two muon envelopes re-form.',
    },
    {
      name: 'Products',
      start: 68,
      end: 84,
      color: '#d2adff',
      title: 'A negative and positive muon leave the interaction.',
      copy: 'Two outgoing particles follow the projected momenta from the shared collision demonstration. Their re-formed envelopes wobble and distort on the surface. The boundaries are illustrative BHSM imagery.',
    },
    {
      name: 'Return',
      start: 84,
      end: 96,
      color: '#71e5eb',
      title: 'Unstable envelopes pop into expanding surface ripples.',
      copy: 'The two envelopes buckle, open and pop in sequence. Their surface ripples visualize the proposed return of energy to the field, without calculating its magnitude or depicting the physical daughters of muon decay.',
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
  return cycleClamp(t * t * t * (t * (t * 6 - 15) + 10));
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
  lift: number;
  ruptureProgress: number;
  ruptureOpacity: number;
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
    lift: 0,
    ruptureProgress: 0,
    ruptureOpacity: 0,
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
  const eventVertex = { x: 600, surfaceY: PARTICLE_SURFACE_Y };
  const incomingRupture = cycleSmooth((t - 58.8) / 2.4);
  const incomingFade = 1 - cycleSmooth((incomingRupture - 0.65) / 0.35);
  // Separate the growing membranes early enough to read as two products;
  // the eased root still starts with zero velocity and preserves event axes.
  const eventReveal = Math.sqrt(cycleSmooth((t - 61.2) / 19.8));
  const eventReset = cycleSmooth((t - 83) / 10);
  const encounterOpacity =
    cycleSmooth((t - 58.8) / 0.8) * (1 - cycleSmooth((t - 60) / 4));
  const parent = body(
    (300 + 225 * travel) * (1 - collision) + eventVertex.x * collision,
    (48 + 8 * detach) * (1 - collision) + 40 * collision,
    cycleSmooth((t - 22.8) / 4.2) * incomingFade,
    0,
  );
  // Only the final neck recoils: the bulb grows out of the crest, rather than
  // lifting a separate sphere away from the surface during its formation.
  parent.lift =
    6 * cycleSmooth((t - 31) / 3) * (1 - cycleSmooth((t - 34) / 3));
  parent.surfaceCoupling = detach * (1 - (parent.lift / 6) * 0.35);
  parent.wobble = 0.01 * cycleSmooth((t - 38) / 6);
  parent.squeeze = -0.26 * cycleSmooth((t - 55.5) / 3.5);
  parent.ruptureProgress = incomingRupture;
  parent.ruptureOpacity =
    cycleSmooth((t - 58.8) / 0.6) * (1 - cycleSmooth((t - 61.2) / 2.2));
  const incoming = body(
    1030 - 430 * cycleSmooth((t - 47) / 13),
    48 * (1 - collision) + 38 * collision,
    cycleSmooth((t - 47) / 2.5) * incomingFade,
    2,
  );
  incoming.squeeze = parent.squeeze;
  incoming.ruptureProgress = incomingRupture;
  incoming.ruptureOpacity = parent.ruptureOpacity;
  // This event reuses the selected channel and four-vectors from the museum's
  // collision exhibit. Geometry and viewing time do not determine its physics.
  const daughters = collisionEvent.outgoing.map((particle, index) => {
    const position = collisionProductPoint(index, eventReveal, eventVertex);
    const reformation = cycleSmooth((t - 61.2) / 4.8);
    const popAt = 83 + index * 6;
    const collapseProgress = cycleSmooth((t - popAt) / 2.2);
    const ruptureProgress = cycleSmooth((t - popAt - 0.9) / 1.8);
    const pop = cycleSmooth((ruptureProgress - 0.65) / 0.35);
    const d = body(
      position.x,
      (5 + 27 * reformation) * (1 - 0.2 * collapseProgress),
      cycleSmooth((t - 61.2) / 0.8) * (1 - pop),
      index + 3,
      position.surfaceY,
    );
    d.wobble =
      (0.13 + 0.06 * cycleSmooth((t - 70) / 10)) *
      (0.8 + 0.2 * Math.sin(motionTime * 1.8 + index) ** 2);
    d.squeeze =
      0.065 *
        Math.sin(motionTime * 1.4 + index * 2.1) *
        (1 - collapseProgress) -
      0.43 * collapseProgress;
    d.collapseProgress = collapseProgress;
    d.ruptureProgress = ruptureProgress;
    d.ruptureOpacity =
      cycleSmooth((t - popAt - 0.9) / 0.45) *
      (1 - cycleSmooth((t - popAt - 2.7) / 1.5));
    const ringAge = Math.max(0, t - popAt - 1.1);
    return {
      ...d,
      label: particle.label,
      charge: particle.charge,
      color: particle.color,
      radius: 32,
      reformation,
      popAt: popAt / PARTICLE_CYCLE_RATE,
      pop,
      returnProgress: collapseProgress,
      returnOpacity: d.ruptureOpacity,
      ringRadius: ringAge * 42,
      ringOpacity:
        cycleSmooth(ringAge / 0.45) *
        Math.exp(-ringAge * 0.14) *
        (1 - cycleSmooth((t - 93) / 3)),
    };
  });
  const merge = 0;
  const mergeBody = body(eventVertex.x, 64, merge, 4);
  const impactAge = Math.max(0, t - 59);
  const pinchAge = Math.max(0, t - 33.4);
  const frame = {
    t: elapsed,
    choreographyTime: t,
    motionTime,
    phaseIndex,
    phase: particleCyclePhases[phaseIndex],
    detach,
    travel,
    collision,
    eventVertex,
    eventReveal,
    eventReset,
    encounterOpacity,
    collisionBurst: {
      ...eventVertex,
      progress: cycleSmooth((t - 58.8) / 4.8),
      opacity: encounterOpacity,
      radius: impactAge * 34,
    },
    crest: cycleSmooth((t - 3) / 21),
    neck: cycleSmooth((t - 23) / 2) * (1 - cycleSmooth((t - 32) / 2)),
    parent,
    incoming,
    daughters,
    merge,
    mergeBody,
    impactRipple: {
      ...eventVertex,
      radius: impactAge * 34,
      opacity:
        cycleSmooth(impactAge / 0.45) *
        Math.exp(-impactAge * 0.1) *
        (1 - cycleSmooth((t - 77) / 7)),
    },
    packets: cycleSmooth(t / 3) * (1 - cycleSmooth((t - 22) / 8)),
    formation: {
      active: t >= 8 && t < 34,
      formed: t >= 34,
      progress: detach,
      visibility: cycleSmooth((t - 8) / 4),
      neckWidth: 128 * (1 - detach),
      neckLift: parent.lift,
      pinchRipple: {
        x: 300,
        surfaceY: PARTICLE_SURFACE_Y,
        radius: pinchAge * 27,
        opacity:
          cycleSmooth(pinchAge / 0.6) *
          Math.exp(-pinchAge * 0.2) *
          (1 - cycleSmooth((t - 43) / 4)),
      },
    },
  };
  for (const bubble of [parent, incoming, mergeBody, ...daughters]) {
    bubble.contactY =
      bubble.surfaceY - particleSurfaceHeight(bubble.x, bubble.surfaceY, frame);
    bubble.y =
      bubble.contactY -
      bubble.lift -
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
  // The crest rounds first; the lower shoulders keep feeding it until the
  // narrow neck closes. A single uniform morph made the whole mound shrink
  // into a ball at once, without a readable fluid bridge below the cap.
  const capProgress = cycleSmooth((t - 24) / 7.5);
  return Array.from({ length: target.length + 1 }, (_, index) => {
    const point = target[(index + 12) % target.length];
    const u = index / target.length;
    const sourceX = 300 + (u - 0.5) * 256;
    const sourceY = particleSurfacePoint(
      sourceX,
      PARTICLE_SURFACE_Y,
      sourceFrame,
    ).y;
    const endpoint = index === 0 || index === target.length;
    const angle = ((index + 12) / target.length) * Math.PI * 2;
    const neckWeight = ((1 + Math.sin(angle)) * 0.5) ** 8;
    const blend =
      capProgress * (1 - neckWeight) + formation.progress * neckWeight;
    const x = (sourceX - parent.x) * (1 - blend) + point.x * blend;
    const endpointRetraction = cycleSmooth((t - 33.4) / 0.6);
    const y = endpoint
      ? PARTICLE_SURFACE_Y -
        particleSurfaceHeight(parent.x + x, PARTICLE_SURFACE_Y, frame) -
        parent.y -
        parent.lift * endpointRetraction
      : (sourceY - parent.y) * (1 - blend) + point.y * blend;
    return { x, y };
  });
}

/** The moving packets used by both the height field and visible ripple fronts. */
export function wavePacketCenters(
  frame: ReturnType<typeof particleCycleFrame>,
) {
  const approach = cycleSmooth(frame.choreographyTime / 20);
  return [95 + 205 * approach, 850 - 550 * approach];
}

/** Shared upright crest profile. Its shoulders drain as the membrane closes.
 * This is a display deformation, not a fluid-dynamics solution.
 */
export function gatheringWaveHeight(
  x: number,
  baseY: number,
  frame: ReturnType<typeof particleCycleFrame>,
) {
  if (frame.formation.progress >= 1) return 0;
  // The remaining surface mound drains into the cap inside its narrowing
  // feet. Keeping its old footprint outside those feet creates two vertical
  // steps where the waterline meets the forming membrane.
  const remainder = 1 - frame.formation.progress;
  const width = (64 - 10 * frame.crest) * remainder;
  const edge = Math.exp(-(((128 * remainder) / width) ** 2));
  const mound = Math.max(
    0,
    (Math.exp(-(((x - 300) / width) ** 2)) - edge) / (1 - edge),
  );
  const depth = Math.exp(-(((baseY - PARTICLE_SURFACE_Y) / 38) ** 2));
  return 92 * frame.crest * mound * depth * remainder;
}

/** Project any water trace through the same field that supplies the birth wave.
 * The closed bulb is drawn over this water; do not draw traces over its front.
 */
export function particleSurfacePoint(
  x: number,
  baseY: number,
  frame: ReturnType<typeof particleCycleFrame>,
) {
  return {
    x,
    y:
      baseY -
      particleSurfaceHeight(x, baseY, frame) -
      gatheringWaveHeight(x, baseY, frame),
  };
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
  // Broad, gently bending currents keep the whole plane moving between events.
  // Integer phase harmonics make both height and velocity repeat at the seam.
  const baseline =
    Math.sin(
      x * 0.021 +
        baseY * 0.034 -
        phase * 6 +
        0.42 * Math.sin(baseY * 0.018 + phase * 2),
    ) *
      3.6 +
    Math.cos(
      x * 0.014 -
        baseY * 0.029 +
        phase * 4 +
        0.28 * Math.cos(x * 0.008 - phase),
    ) *
      2.1 +
    Math.sin(x * 0.043 + baseY * 0.016 - phase * 9) * 0.8;
  const packets =
    wavePacketCenters(f).reduce(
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
      spreadingWaveHeight(distance, daughter.ringRadius, daughter.ringOpacity, 22)
    );
  }, 0);
  const impactDistance = Math.hypot(
    x - f.impactRipple.x,
    (baseY - f.impactRipple.surfaceY) * 2.5,
  );
  const impact = spreadingWaveHeight(
    impactDistance,
    f.impactRipple.radius,
    f.impactRipple.opacity,
    25,
  );
  const pinch = f.formation.pinchRipple;
  const pinchDistance = Math.hypot(x - pinch.x, (baseY - pinch.surfaceY) * 2.5);
  const recoil =
    Math.exp(-(((pinchDistance - pinch.radius) / 32) ** 2)) *
    Math.cos((pinchDistance - pinch.radius) * 0.085) *
    7 *
    pinch.opacity;
  return baseline + packets + contacts + returning + impact + recoil;
}

/** A strong leading front followed by two smaller water waves after rupture. */
function spreadingWaveHeight(
  distance: number,
  radius: number,
  opacity: number,
  amplitude: number,
) {
  return [0, 38, 76].reduce((height, offset, index) => {
    const front = radius - offset;
    const birth = cycleSmooth(front / 18);
    const displacement = distance - Math.max(0, front);
    return (
      height +
      Math.exp(-((displacement / 26) ** 2)) *
        Math.cos(displacement * 0.075) *
        amplitude *
        (1 - index * 0.28) *
        opacity *
        birth
    );
  }, 0);
}
