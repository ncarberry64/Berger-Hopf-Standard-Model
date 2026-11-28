import test from 'node:test';
import assert from 'node:assert/strict';
import {
  PARTICLE_CYCLE_SECONDS,
  particleCyclePhases,
  particleCycleFrame,
  particleSurfaceHeight,
  bubbleOutline,
  bubbleBottomExtent,
} from '../lib/particle-cycle.ts';

const bodies = (frame) => [
  frame.parent,
  frame.incoming,
  frame.mergeBody,
  ...frame.daughters,
];

test('the slower seven-stage loop gives separation and collision time and joins without a seam', () => {
  assert.equal(PARTICLE_CYCLE_SECONDS, 96);
  assert.equal(particleCyclePhases[0].start, 0);
  assert.equal(particleCyclePhases.at(-1).end, PARTICLE_CYCLE_SECONDS);
  for (let i = 1; i < particleCyclePhases.length; i++)
    assert.equal(particleCyclePhases[i - 1].end, particleCyclePhases[i].start);
  for (const name of ['Separation', 'Collision']) {
    const phase = particleCyclePhases.find((p) => p.name === name);
    assert.ok(phase.end - phase.start >= 14);
  }
  assert.deepEqual(particleCycleFrame(96), particleCycleFrame(0));
  for (const x of [50, 300, 550, 900])
    for (const y of [300, 344, 420])
      assert.ok(
        Math.abs(
          particleSurfaceHeight(x, y, 95.9999) - particleSurfaceHeight(x, y, 0),
        ) < 0.01,
      );
});

test('the crest forms a neck and settles into a bubble that rides the surface', () => {
  assert.ok(particleCycleFrame(23.9).crest > 0.99);
  assert.equal(particleCycleFrame(10).parent.opacity, 0);
  assert.ok(particleCycleFrame(28).neck > 0.9);
  const traveling = particleCycleFrame(42);
  assert.equal(traveling.neck, 0);
  assert.equal(traveling.parent.opacity, 1);
  assert.ok(traveling.parent.x > 300);
  assert.ok(traveling.parent.y > particleCycleFrame(26).parent.y + 100);
  assert.ok(particleSurfaceHeight(300, 344, 23.9) > 130);
});

test('every visible bubble and joined body remains seated on the deformed surface', () => {
  for (let t = 0; t < 96; t += 0.25) {
    const frame = particleCycleFrame(t);
    for (const b of bodies(frame).filter((b) => b.opacity > 0.001)) {
      const bottom =
        b.y +
        bubbleBottomExtent(b.r, b.wobble, frame.motionTime, b.seed, b.squeeze);
      assert.ok(
        Math.abs(bottom - b.contactY) < 1e-9,
        'floating bubble at ' + t,
      );
      assert.ok(
        Math.abs(
          b.contactY -
            (b.surfaceY - particleSurfaceHeight(b.x, b.surfaceY, frame)),
        ) < 1e-9,
      );
      assert.ok(Number.isFinite(b.y) && b.r > 0);
    }
  }
  const coupled = particleCycleFrame(46);
  const silent = { ...coupled, parent: { ...coupled.parent, opacity: 0 } };
  assert.ok(
    Math.abs(
      particleSurfaceHeight(coupled.parent.x, 344, coupled) -
        particleSurfaceHeight(coupled.parent.x, 344, silent),
    ) > 0.5,
    'contact must deform the surface rather than only reposition the bubble',
  );
});

test('contact compresses and briefly recoils before three daughters spread over the surface', () => {
  const before = particleCycleFrame(54);
  const contact = particleCycleFrame(60);
  const recoil = particleCycleFrame(61);
  assert.ok(
    before.incoming.x - before.parent.x > before.incoming.r + before.parent.r,
  );
  assert.ok(
    contact.incoming.x - contact.parent.x <
      contact.incoming.r + contact.parent.r,
  );
  assert.ok(contact.parent.squeeze > 0.2);
  assert.ok(
    recoil.incoming.x - recoil.parent.x > contact.incoming.x - contact.parent.x,
  );
  const daughters = particleCycleFrame(79).daughters;
  assert.ok(daughters.every((d) => d.opacity === 1));
  assert.equal(new Set(daughters.map((d) => d.x)).size, 3);
  assert.ok(daughters.some((d) => d.surfaceY !== 344));
});

test('daughters flatten and rupture slowly in sequence directly into spreading contact ripples', () => {
  const starts = particleCycleFrame(80).daughters.map((d) => d.popAt);
  for (const [index, start] of starts.entries()) {
    const early = particleCycleFrame(start + 0.5).daughters[index];
    const collapsing = particleCycleFrame(start + 2).daughters[index];
    const returned = particleCycleFrame(start + 3.3).daughters[index];
    assert.ok(early.opacity > 0.99);
    assert.ok(collapsing.opacity > 0 && collapsing.opacity < 1);
    assert.ok(collapsing.squeeze < 0 && collapsing.r < early.r);
    assert.ok(collapsing.ringOpacity > 0);
    assert.equal(returned.opacity, 0);
    assert.ok(returned.ringRadius > collapsing.ringRadius);
    if (index < 2)
      assert.equal(
        particleCycleFrame(start + 3.3).daughters[index + 1].opacity,
        1,
      );
  }
});

test('cubic membranes remain smooth and independently deform while preserving their lower contact pole', () => {
  assert.notEqual(bubbleOutline(40, 0.1, 39, 3), bubbleOutline(40, 0.1, 39, 4));
  for (const [t, b] of [28, 48, 60, 79, 83, 88, 92].flatMap((t) =>
    bodies(particleCycleFrame(t)).map((b) => [t, b]),
  )) {
    const frame = particleCycleFrame(t);
    const path = bubbleOutline(
      b.r,
      b.wobble,
      frame.motionTime,
      b.seed,
      b.squeeze,
    );
    assert.ok(path.includes(' C') && !path.includes('L') && path.endsWith('Z'));
    const values = path.match(/-?\d+(?:\.\d+)?/g).map(Number);
    assert.ok(values.every(Number.isFinite));
    let x0 = values[0],
      y0 = values[1],
      maxY = -Infinity;
    for (let i = 2; i < values.length; i += 6) {
      const [x1, y1, x2, y2, x3, y3] = values.slice(i, i + 6);
      for (const u of [0, 0.25, 0.5, 0.75, 1]) {
        const v = 1 - u;
        maxY = Math.max(
          maxY,
          v ** 3 * y0 + 3 * v ** 2 * u * y1 + 3 * v * u ** 2 * y2 + u ** 3 * y3,
        );
      }
      x0 = x3;
      y0 = y3;
    }
    assert.ok(
      Math.abs(
        maxY -
          bubbleBottomExtent(
            b.r,
            b.wobble,
            frame.motionTime,
            b.seed,
            b.squeeze,
          ),
      ) < 0.06,
    );
  }
});

test('stage boundaries introduce no position or surface jumps', () => {
  for (const t of [
    ...particleCyclePhases.slice(1).map((p) => p.start),
    27,
    32,
    61,
    71,
    81.5,
    86,
    90,
    93,
  ]) {
    const before = particleCycleFrame(t - 0.001),
      after = particleCycleFrame(t + 0.001);
    for (const [index, a] of bodies(before).entries()) {
      const b = bodies(after)[index];
      assert.ok(Math.abs(a.x - b.x) < 0.1 && Math.abs(a.y - b.y) < 0.1);
      assert.ok(Math.abs(a.opacity - b.opacity) < 0.005);
    }
  }
});
