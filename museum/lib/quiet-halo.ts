// Illustrative trajectories in disk radii and presentation seconds. They do
// not propagate the paper's spherical equilibrium model into a birth history.
export type Point = { x: number; y: number; z: number };
export const cycle = 54;
export const encounters = [38.1, 41.7] as const;
export const tau = 2 * Math.PI;
export function ramp(a: number, b: number, t: number) {
  const u = Math.max(0, Math.min(1, (t - a) / (b - a)));
  return u * u * (3 - 2 * u);
}

export function generator(seed: number) {
  return () => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 4294967296;
  };
}

const random = generator(25103068);

type Orbit = {
  node: number;
  tilt: number;
  axis: number;
  eccentricity: number;
  crossing: number;
};

function inclined(along: number, across: number, node: number, tilt: number) {
  const u = across * Math.cos(tilt);
  return {
    x: along * Math.cos(node) - u * Math.sin(node),
    y: along * Math.sin(node) + u * Math.cos(node),
    z: across * Math.sin(tilt),
  };
}

// In the sketch the disk crossing at pericentre starts each new orbit.
// Kepler ellipses give a continuous arc that slows near its outer turn.
function orbit(o: Orbit, time: number): Point {
  const e = o.eccentricity;
  const mean = ((time - o.crossing) * 0.18) / o.axis ** 1.5;
  let angle = mean;
  for (let i = 0; i < 4; i++)
    angle -= (angle - e * Math.sin(angle) - mean) / (1 - e * Math.cos(angle));
  return inclined(
    o.axis * (Math.cos(angle) - e),
    o.axis * Math.sqrt(1 - e * e) * Math.sin(angle),
    o.node,
    o.tilt,
  );
}

export type Remnant = Orbit & {
  born: number;
  older: boolean;
  mass: number;
  mergeAt?: number;
};

const primary: Remnant = {
  node: 0.62,
  tilt: 1.05,
  axis: 0.77,
  eccentricity: 0.18,
  crossing: 33.7,
  born: -30,
  older: true,
  mass: 36,
};
const companions = encounters.map((mergeAt, i) => ({
  ...primary,
  older: false,
  mass: i ? 8 : 12,
  born: 9.2 + i * 7.1,
  crossing: 9.2 + i * 7.1,
  axis: i ? 0.626 : 0.8,
  tilt: i ? 0.66 : 1.37,
  node: i ? 0.4 : 0.86,
  mergeAt,
}));

// The paper's Table 3 remnant number spectrum favours smaller objects.
// The three featured participants and their ages are storyboard choices.
export const remnants: Remnant[] = [
  primary,
  ...companions,
  ...Array.from({ length: 74 }, (_, i) => {
    const mass =
      (5 ** -1.3 + random() * (50 ** -1.3 - 5 ** -1.3)) ** (-1 / 1.3);
    const older = mass > 23;
    const born = older ? -30 : 1.2 + ((i * 0.618034) % 1) * 31;
    return {
      node: random() * tau,
      tilt: (random() < 0.5 ? -1 : 1) * (0.32 + random() * 1.15),
      axis: 0.43 + random() * 0.55,
      eccentricity: 0.12 + random() * 0.34,
      crossing: older ? -random() * 24 : born,
      born,
      mass,
      older,
    };
  }),
];

function blend(a: Point, b: Point, f: number) {
  return {
    x: a.x + (b.x - a.x) * f,
    y: a.y + (b.y - a.y) * f,
    z: a.z + (b.z - a.z) * f,
  };
}

function binaryOffset(left: number) {
  const distance = 0.175 * Math.sqrt(Math.max(0, left) / 3);
  const phase = -12 * Math.sqrt(Math.max(0, left) + 0.045);
  return inclined(
    Math.cos(phase) * distance,
    Math.sin(phase) * distance,
    0.34,
    -0.84,
  );
}

export function remnantAt(body: Remnant, t: number) {
  const path = orbit(body, t);
  if (body !== primary && !body.mergeAt) return path;
  const barycentre = orbit(primary, t);
  for (const other of companions) {
    if (body !== primary && body !== other) continue;
    const left = other.mergeAt - t;
    if (left < 0 || left > 5.4) continue;
    const offset = binaryOffset(left);
    const fraction = other.mass / (primary.mass + other.mass);
    const k = body === primary ? -fraction : 1 - fraction;
    const partner = {
      x: barycentre.x + k * offset.x,
      y: barycentre.y + k * offset.y,
      z: barycentre.z + k * offset.z,
    };
    const weight = ramp(5.4, 2.9, left);
    if (body !== primary) return blend(path, partner, weight);
    // The second companion can approach during the first encounter, but
    // the primary must meet its first partner before starting a new spiral.
    const wobble = k * weight * ramp(3.6, 2.9, left);
    path.x += offset.x * wobble;
    path.y += offset.y * wobble;
    path.z += offset.z * wobble;
  }
  return path;
}

export function encounterCentre(t: number) {
  return orbit(primary, t);
}

// Display radius in marker units. Growth is a visual cue, not a mass calculation.
export function markerRadius(body: Remnant, t: number) {
  if (body.mergeAt && t >= body.mergeAt) return 0;
  const size = 0.6 + Math.sqrt(body.mass);
  if (body !== primary) return size;
  return (
    size +
    encounters.reduce((sum, t0) => sum + ramp(t0 - 0.07, t0 + 0.28, t), 0)
  );
}

export const material = Array.from({ length: 100 }, (_, index) => ({
  start: 1 + (index % 10) * 1.36 + random() * 0.85,
  node: (index % 10) * 2.4 + random() * 0.18,
  radius: 0.34 + random() * 0.32,
  direction: index % 2 ? 1 : -1,
  escapes: random() < 0.38,
  duration: 6 + random() * 5,
  speed: 0.64 + random() * 0.56,
}));

// Different launch velocities produce two illustrative outcomes. Bound
// material crosses the disk again, and the outbound stream continues away.
export function materialAt(p: (typeof material)[number], t: number) {
  const u = Math.max(0, (t - p.start) / p.duration);
  const r =
    p.radius + p.speed * (p.escapes ? 1.5 * u : 0.22 * Math.sin(Math.PI * u));
  const angle = p.node + (p.escapes ? 0.85 * Math.log1p(u * 3) : u * 2.1);
  const z =
    p.direction *
    p.speed *
    (p.escapes ? 1.28 * u : 0.64 * Math.sin(Math.PI * Math.min(1, u)));
  return { x: r * Math.cos(angle), y: r * Math.sin(angle), z };
}
