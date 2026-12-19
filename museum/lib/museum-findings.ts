// The historical shape has a charge calibration. Do not refit the modes or
// the shape to measured masses. The archive comparison uses unrounded weights.
export const shape = 1.157054135733433;

const assignments = [
  ['Muon / tau', 'charged_leptons.middle', 5, 2, 11],
  ['Electron / tau', 'charged_leptons.light', 9, 3, 12],
  ['Charm / top', 'up_quarks.middle', 6, 0, 11],
  ['Up / top', 'up_quarks.light', 10, 1, 13],
  ['Strange / bottom', 'down_quarks.middle', 6, 3, 11],
  ['Down / bottom', 'down_quarks.light', 8, 2, 11],
] as const;

export const bareRatios = assignments.map(([label, key, k, j, digits]) => {
  const lambda = k * (k + 2) + (shape ** 2 - 1) * (k - 2 * j) ** 2;
  const ratio = Math.exp(-lambda / (4 * Math.PI));
  return { label, key, k, j, lambda, ratio, display: ratio.toFixed(digits) };
});

// Illustrative inputs in consistent arbitrary units. Both paths use the
// same tree-level calibration, never a second dimensional observable.
export const scaleCases = [
  { vHat: 0.4, gf: 0.12 },
  { vHat: 1, gf: 1 },
  { vHat: 2.7, gf: 0.03 },
].map(({ vHat, gf }) => {
  const v = 1 / Math.sqrt(Math.SQRT2 * gf);
  const cF = 1 / (Math.SQRT2 * vHat ** 2);
  return { vHat, gf, cF, electroweak: v / vHat, universal: Math.sqrt(cF / gf) };
});

// The offsets are drawing angles only. No mixing matrix, trajectory or
// flavor probabilities can be inferred from the coordinate dictionary.
export function neutralModes(commonDegrees: number) {
  return [
    [0, 0, 0],
    [3, 0, 60],
    [3, 1, 150],
  ].map(([k, j, angle]) => ({
    k,
    j,
    q: k - 2 * j,
    degrees: angle + commonDegrees,
  }));
}
