import { smooth } from './atlas-motion.ts';

// The cosmic film finishes on this same 84-unit white sphere. The short
// negative pre-roll in the tour needs the same traveling waves as t >= 0.
export const coreRadius = 84;
export const fieldSpacing = 6.1;

export function coreFrame(t: number) {
  const zoom = smooth(t, 0.68, 0.94);
  const flatten = smooth(t, 0.84, 0.96);
  // As the camera approaches, each crest meets every third field ring.
  // Use floor for phase so rewinding across zero preserves the motion.
  const turns = (10 * t - 9 * Math.max(0, 0.87 - t) ** 2) / 3;
  return {
    radius: coreRadius / (1 - 0.8 * zoom),
    offset: 43 + (10 + 4 * Math.sin(6 * t)) * (1 - zoom),
    tilt: (24 * Math.cos(5 * t) + 6) * (1 - zoom),
    phase: turns - Math.floor(turns),
    height: 1 - 0.36 * flatten,
    field: smooth(t, 0.87, 1),
  };
}

// A wave travels an arc length along the sphere from a source offset to
// the right of center. Its projection is an ellipse. Clip the arc where
// its depth reaches zero so the far side never shows through the sphere.
export function surfaceRipple(
  radius: number,
  offset: number,
  distance: number,
) {
  if (distance <= 0 || distance >= Math.PI * radius) return '';
  const angle = distance / radius;
  const sinBeta = offset / radius;
  const cosBeta = Math.sqrt(1 - sinBeta * sinBeta);
  const cx = offset * Math.cos(angle);
  const ry = radius * Math.sin(angle);
  const rx = ry * cosBeta;
  const horizon = (-cosBeta * Math.cos(angle)) / (sinBeta * Math.sin(angle));
  if (horizon >= 1) return '';
  if (horizon <= -1) {
    return `M${cx - rx} 0 a${rx} ${ry} 0 1 1 ${2 * rx} 0 a${rx} ${ry} 0 1 1 ${-2 * rx} 0Z`;
  }
  const x = cx - rx * horizon;
  const y = ry * Math.sqrt(1 - horizon * horizon);
  return `M${x} ${-y} A${rx} ${ry} 0 ${horizon < 0 ? 1 : 0} 0 ${x} ${y}`;
}
