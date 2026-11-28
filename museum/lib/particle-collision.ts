import { collisionDemo, type FourVector } from './collision-demo.ts';
import { demos } from './collision-scenarios.ts';

export type CollisionScenario = (typeof demos)[number];
export type CollisionParticle = {
  label: string;
  color: string;
  charge: number;
  massGeV: number;
  fourVector: FourVector;
};

const selectedScenario = demos.find((scenario) => scenario.id === 'muon-pair');
if (!selectedScenario)
  throw new Error('The museum muon-pair example is missing');

/** A selected conventional event reused from the collision exhibit.
 * The inputs choose its channel and angle; no rate or BHSM dynamics is inferred.
 */
export function createParticleCollisionEvent(
  scenario: CollisionScenario = selectedScenario!,
) {
  const kinematics = collisionDemo(
    scenario.energy,
    scenario.masses,
    scenario.angle,
    scenario.charges,
  );
  if (
    kinematics.status !== 'kinematics-only' ||
    kinematics.incoming.length !== 2 ||
    kinematics.outgoing.length !== 2 ||
    kinematics.residual === null ||
    kinematics.residual > 1e-10
  )
    throw new Error(
      'The selected collision must be open and conserve four-momentum',
    );

  const particles = (
    vectors: FourVector[],
    incoming: boolean,
  ): CollisionParticle[] =>
    vectors.map((fourVector, index) => ({
      label: incoming ? scenario.incomingLabels[index] : scenario.labels[index],
      color: scenario.colors[index],
      charge: scenario.charges[index + (incoming ? 0 : 2)],
      massGeV: scenario.masses[index + (incoming ? 0 : 2)],
      fourVector,
    }));

  return {
    id: scenario.id,
    title: scenario.title,
    description: scenario.text,
    classification: 'selected-two-body-kinematics' as const,
    measuredEvent: false,
    bhsmPrediction: false,
    energyGeV: scenario.energy,
    angleDegrees: scenario.angle,
    conservationResidualGeV: kinematics.residual,
    incoming: particles(kinematics.incoming, true),
    outgoing: particles(kinematics.outgoing, false),
    source: {
      exhibit: '#science-decays',
      scenarioFile: 'lib/collision-scenarios.ts',
      kinematicsFile: 'lib/collision-demo.ts',
    },
    scope:
      'Chosen channel and angle with reference masses; four-momentum and charge checked. Display distances and timing are illustrative, not detector tracks, a cross-section or a physical lifetime.',
  };
}

export const collisionEvent = createParticleCollisionEvent();
export type ParticleCollisionEvent = typeof collisionEvent;
export const COLLISION_SURFACE_DEPTH_SCALE = 0.29;

type ProjectionOptions = {
  x?: number;
  surfaceY?: number;
  distance?: number;
  event?: ParticleCollisionEvent;
};

/** Straight rest-frame momentum directions projected onto the oblique surface.
 * The incoming beam axis pz maps to x; transverse px maps to water depth.
 */
export function collisionProductPoint(
  index: number,
  progress: number,
  {
    x = 600,
    surfaceY = 344,
    distance = 260,
    event = collisionEvent,
  }: ProjectionOptions = {},
) {
  if (
    !Number.isInteger(index) ||
    index < 0 ||
    index >= event.outgoing.length ||
    ![progress, x, surfaceY, distance].every(Number.isFinite) ||
    distance < 0
  )
    throw new Error(
      'A valid product, finite projection and nonnegative distance are required',
    );
  const { px, py, pz } = event.outgoing[index].fourVector;
  const momentum = Math.hypot(px, py, pz);
  if (!Number.isFinite(momentum) || momentum <= 0)
    throw new Error('The outgoing product must have nonzero finite momentum');
  const travel = Math.max(0, Math.min(1, progress)) * distance;
  return {
    x: x + (pz / momentum) * travel,
    surfaceY:
      surfaceY + (px / momentum) * travel * COLLISION_SURFACE_DEPTH_SCALE,
  };
}

export function collisionProductPath(
  index: number,
  progress: number,
  options: ProjectionOptions = {},
) {
  return Array.from({ length: 33 }, (_, sample) =>
    collisionProductPoint(index, (progress * sample) / 32, options),
  );
}
