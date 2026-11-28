import test from 'node:test';
import assert from 'node:assert/strict';
import { demos } from '../lib/collision-scenarios.ts';
import { collisionDemo } from '../lib/collision-demo.ts';
import {
  collisionEvent,
  createParticleCollisionEvent,
  collisionProductPoint,
  collisionProductPath,
  COLLISION_SURFACE_DEPTH_SCALE,
} from '../lib/particle-collision.ts';

test('the welcome event reuses the existing collision channel, masses and computed vectors', () => {
  const scenario = demos.find((demo) => demo.id === 'muon-pair');
  const reference = collisionDemo(
    scenario.energy,
    scenario.masses,
    scenario.angle,
    scenario.charges,
  );
  assert.equal(collisionEvent.id, scenario.id);
  assert.equal(collisionEvent.energyGeV, scenario.energy);
  assert.equal(collisionEvent.angleDegrees, scenario.angle);
  assert.deepEqual(
    collisionEvent.incoming.map((p) => p.label),
    ['e⁻', 'e⁺'],
  );
  assert.deepEqual(
    collisionEvent.outgoing.map((p) => p.label),
    ['μ⁻', 'μ⁺'],
  );
  assert.deepEqual(
    collisionEvent.incoming.map((p) => p.fourVector),
    reference.incoming,
  );
  assert.deepEqual(
    collisionEvent.outgoing.map((p) => p.fourVector),
    reference.outgoing,
  );
  assert.deepEqual(
    [...collisionEvent.incoming, ...collisionEvent.outgoing].map(
      (p) => p.massGeV,
    ),
    scenario.masses,
  );
  assert.equal(collisionEvent.measuredEvent, false);
  assert.equal(collisionEvent.bhsmPrediction, false);
});

test('the selected electron event conserves charge, four-momentum and each mass shell', () => {
  const { incoming, outgoing } = collisionEvent;
  assert.equal(incoming.length, 2);
  assert.equal(outgoing.length, 2);
  const sum = (particles, key) =>
    particles.reduce((total, p) => total + p.fourVector[key], 0);
  for (const key of ['E', 'px', 'py', 'pz'])
    assert.ok(Math.abs(sum(incoming, key) - sum(outgoing, key)) < 1e-12);
  assert.equal(
    incoming.reduce((q, p) => q + p.charge, 0),
    outgoing.reduce((q, p) => q + p.charge, 0),
  );
  for (const particle of [...incoming, ...outgoing]) {
    const { E, px, py, pz } = particle.fourVector;
    assert.ok(
      Math.abs(E * E - px * px - py * py - pz * pz - particle.massGeV ** 2) <
        1e-12,
    );
  }
  assert.ok(collisionEvent.conservationResidualGeV < 1e-12);
});

test('both products start at one vertex and retain opposite momentum directions on the water plane', () => {
  const origin = { x: 600, surfaceY: 344 };
  for (const index of [0, 1])
    assert.deepEqual(collisionProductPoint(index, 0), origin);
  const theta = (collisionEvent.angleDegrees * Math.PI) / 180;
  for (const progress of [0.1, 0.4, 1]) {
    const first = collisionProductPoint(0, progress);
    const second = collisionProductPoint(1, progress);
    assert.ok(Math.abs(first.x + second.x - origin.x * 2) < 1e-10);
    assert.ok(
      Math.abs(first.surfaceY + second.surfaceY - origin.surfaceY * 2) < 1e-10,
    );
    const dx = first.x - origin.x;
    const depth =
      (first.surfaceY - origin.surfaceY) / COLLISION_SURFACE_DEPTH_SCALE;
    assert.ok(Math.abs(Math.atan2(depth, dx) - theta) < 1e-12);
    assert.ok(Math.abs(Math.hypot(dx, depth) - 260 * progress) < 1e-10);
  }
  const path = collisionProductPath(0, 0.7, {
    x: 520,
    surfaceY: 330,
    distance: 180,
  });
  assert.deepEqual(path[0], { x: 520, surfaceY: 330 });
  assert.deepEqual(
    path.at(-1),
    collisionProductPoint(0, 0.7, { x: 520, surfaceY: 330, distance: 180 }),
  );
});

test('closed or charge-blocked channels do not become displayed particle events', () => {
  const scenario = demos.find((demo) => demo.id === 'muon-pair');
  assert.throws(() =>
    createParticleCollisionEvent({ ...scenario, energy: 0.1 }),
  );
  assert.throws(() =>
    createParticleCollisionEvent({ ...scenario, charges: [-1, -1, -1, 1] }),
  );
  for (const index of [-1, 2, 0.5])
    assert.throws(() => collisionProductPoint(index, 0.5));
  assert.throws(() => collisionProductPoint(0, NaN));
  assert.deepEqual(collisionProductPoint(0, -1), collisionProductPoint(0, 0));
  assert.deepEqual(collisionProductPoint(0, 2), collisionProductPoint(0, 1));
});
