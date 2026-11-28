import test from 'node:test';
import assert from 'node:assert/strict';
import {
  collisionEvent,
  collisionProductPoint,
} from '../lib/particle-collision.ts';
import {
  PARTICLE_CYCLE_SECONDS,
  PARTICLE_CYCLE_RATE,
  particleCyclePhases,
  particleCycleFrame,
  particleSurfaceHeight,
  particleSurfacePoint,
  gatheringWaveHeight,
  wavePacketCenters,
  bubbleOutline,
  bubbleBottomExtent,
  fluidCrestPoints,
  fluidCrestOutline,
  fluidCrestUpperPath,
} from '../lib/particle-cycle.ts';

// Sample authored choreography consistently at the public playback rate.
const frameAt = (time) => particleCycleFrame(time / PARTICLE_CYCLE_RATE);
const surfaceAt = (x, y, time) =>
  particleSurfaceHeight(
    x,
    y,
    typeof time === 'number' ? time / PARTICLE_CYCLE_RATE : time,
  );

const bodies = (frame) => [
  ...(frame.formation.formed ? [frame.parent] : []),
  frame.incoming,
  frame.mergeBody,
  ...frame.daughters,
];

test('the faster 24-second loop preserves seven stages and joins without a seam', () => {
  assert.equal(PARTICLE_CYCLE_SECONDS, 24);
  assert.equal(particleCyclePhases[0].start, 0);
  assert.equal(particleCyclePhases.at(-1).end, PARTICLE_CYCLE_SECONDS);
  for (let i = 1; i < particleCyclePhases.length; i++)
    assert.equal(particleCyclePhases[i - 1].end, particleCyclePhases[i].start);
  for (const name of ['Separation', 'Collision']) {
    const phase = particleCyclePhases.find((p) => p.name === name);
    assert.ok(phase.end - phase.start >= 3.5);
  }
  assert.deepEqual(particleCycleFrame(24), particleCycleFrame(0));
  assert.equal(particleCycleFrame(6).phase.name, 'Separation');
  assert.equal(particleCycleFrame(14).phase.name, 'Collision');
  assert.equal(particleCycleFrame(22).phase.name, 'Return');
  for (const x of [50, 300, 550, 900])
    for (const y of [300, 344, 420])
      assert.ok(Math.abs(surfaceAt(x, y, 95.9999) - surfaceAt(x, y, 0)) < 0.01);
});

test('the crest forms a neck and settles into a bubble that rides the surface', () => {
  assert.ok(frameAt(23.9).crest > 0.99);
  assert.equal(frameAt(10).parent.opacity, 0);
  assert.ok(frameAt(28).neck > 0.9);
  const traveling = frameAt(42);
  assert.equal(traveling.neck, 0);
  assert.equal(traveling.parent.opacity, 1);
  assert.ok(traveling.parent.x > 300);
  assert.ok(Math.abs(traveling.parent.contactY - 344) < 8);
  const mound = fluidCrestPoints(frameAt(23.9));
  assert.ok(
    Math.max(mound[0].y, mound.at(-1).y) - Math.min(...mound.map((p) => p.y)) >
      85,
  );
  assert.ok(frameAt(34).formation.formed);
});

test('every visible particle remains seated on the deformed water plane', () => {
  for (let t = 0; t < 96; t += 0.25) {
    const frame = frameAt(t);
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
          b.contactY - (b.surfaceY - surfaceAt(b.x, b.surfaceY, frame)),
        ) < 1e-9,
      );
      assert.ok(Number.isFinite(b.y) && b.r > 0);
      assert.ok(
        b.surfaceY > 260 && b.surfaceY < 425,
        'a projected track left the visible plane',
      );
    }
  }
  const coupled = frameAt(46);
  const silent = { ...coupled, parent: { ...coupled.parent, opacity: 0 } };
  assert.ok(
    Math.abs(
      surfaceAt(coupled.parent.x, 344, coupled) -
        surfaceAt(coupled.parent.x, 344, silent),
    ) > 0.5,
    'contact must deform the surface rather than only reposition the bubble',
  );
});

test('the newborn electron meets the positron and produces exactly the shared muon pair', () => {
  const pilot = frameAt(48);
  assert.ok(pilot.parent.opacity === 1 && pilot.parent.r === 56);
  const approaching = frameAt(58);
  assert.ok(approaching.parent.x < 600 && approaching.incoming.x > 600);
  assert.ok(approaching.parent.r < 56 && approaching.parent.r > 18);
  const vertex = frameAt(60);
  assert.equal(vertex.parent.x, 600);
  assert.equal(vertex.incoming.x, 600);
  assert.equal(vertex.parent.opacity, 0);
  assert.equal(vertex.incoming.opacity, 0);
  assert.equal(vertex.eventReveal, 0);
  assert.equal(vertex.encounterOpacity, 1);
  assert.equal(vertex.daughters.length, 2);
  assert.ok(
    vertex.daughters.every(
      (p) => p.x === 600 && p.surfaceY === 344 && p.opacity === 0,
    ),
  );
  for (const t of [62, 68, 75, 82]) {
    const frame = frameAt(t);
    assert.equal(frame.parent.opacity + frame.incoming.opacity, 0);
    assert.deepEqual(
      frame.daughters.map((p) => p.label),
      ['μ⁻', 'μ⁺'],
    );
    assert.deepEqual(
      frame.daughters.map((p) => p.charge),
      [-1, 1],
    );
    for (const [i, p] of frame.daughters.entries()) {
      const projected = collisionProductPoint(
        i,
        frame.eventReveal,
        frame.eventVertex,
      );
      assert.equal(p.x, projected.x);
      assert.equal(p.surfaceY, projected.surfaceY);
      assert.equal(p.label, collisionEvent.outgoing[i].label);
      assert.ok(p.opacity > 0.99);
    }
  }
});

test('the final display reset does not depict a false muon decay or rupture', () => {
  const visible = frameAt(84);
  const fading = frameAt(89);
  const reset = frameAt(94);
  assert.equal(visible.eventReset, 0);
  assert.ok(fading.eventReset > 0 && fading.eventReset < 1);
  assert.equal(reset.eventReset, 1);
  for (let i = 0; i < 2; i++) {
    assert.equal(visible.daughters[i].opacity, 1);
    assert.ok(
      fading.daughters[i].opacity > 0 && fading.daughters[i].opacity < 1,
    );
    assert.equal(reset.daughters[i].opacity, 0);
    for (const f of [visible, fading, reset]) {
      const p = f.daughters[i];
      assert.equal(p.r, 22);
      assert.equal(p.squeeze, 0);
      assert.equal(p.pop, 0);
      assert.equal(p.collapseProgress, 0);
      assert.equal(p.ruptureOpacity, 0);
      assert.equal(p.returnOpacity, 0);
    }
  }
});

test('cubic membranes remain smooth and independently deform while preserving their lower contact pole', () => {
  assert.notEqual(bubbleOutline(40, 0.1, 39, 3), bubbleOutline(40, 0.1, 39, 4));
  for (const [t, b] of [28, 48, 60, 79, 83, 88, 92].flatMap((t) =>
    bodies(frameAt(t)).map((b) => [t, b]),
  )) {
    const frame = frameAt(t);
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
    let y0 = values[1],
      maxY = -Infinity;
    for (let i = 2; i < values.length; i += 6) {
      const [, y1, , y2, , y3] = values.slice(i, i + 6);
      for (const u of [0, 0.25, 0.5, 0.75, 1]) {
        const v = 1 - u;
        maxY = Math.max(
          maxY,
          v ** 3 * y0 + 3 * v ** 2 * u * y1 + 3 * v * u ** 2 * y2 + u ** 3 * y3,
        );
      }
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
    ...particleCyclePhases.slice(1).map((p) => p.start * PARTICLE_CYCLE_RATE),
    27,
    32,
    34,
    61,
    71,
    81.5,
    86,
    90,
    93,
  ]) {
    const before = frameAt(t - 0.0001),
      after = frameAt(t + 0.0001);
    const previous = [
      before.parent,
      before.incoming,
      before.mergeBody,
      ...before.daughters,
    ];
    const next = [
      after.parent,
      after.incoming,
      after.mergeBody,
      ...after.daughters,
    ];
    for (const [index, a] of previous.entries()) {
      const b = next[index];
      assert.ok(Math.abs(a.x - b.x) < 0.1 && Math.abs(a.y - b.y) < 0.1);
      assert.ok(Math.abs(a.opacity - b.opacity) < 0.005);
    }
  }
});

test('the initial fluid interface is one wide wave gathering into its own rounded cap', () => {
  let previousHeight = 0;
  for (const t of [12, 18, 24]) {
    const frame = frameAt(t);
    assert.equal(frame.formation.formed, false);
    const points = fluidCrestPoints(frame);
    assert.equal(points.length, 49);
    assert.equal(points.at(-1).x - points[0].x, 256);
    for (const point of [points[0], points.at(-1)]) {
      const x = point.x + frame.parent.x;
      assert.ok(
        Math.abs(point.y + frame.parent.y - (344 - surfaceAt(x, 344, frame))) <
          1e-9,
      );
    }
    const height =
      Math.max(points[0].y, points.at(-1).y) -
      Math.min(...points.map((p) => p.y));
    assert.ok(height > previousHeight);
    assert.ok(height < 115, 'the gathering wave became a tall detached tower');
    previousHeight = height;
    assert.notEqual(
      fluidCrestOutline(frame),
      bubbleOutline(
        frame.parent.r,
        frame.parent.wobble,
        frame.motionTime,
        frame.parent.seed,
        frame.parent.squeeze,
      ),
    );
    assert.ok(!fluidCrestUpperPath(frame).endsWith('Z'));
  }
});

test('the upright cap has attached feet that converge continuously to the closed membrane', () => {
  let previousWidth = Infinity;
  for (let t = 24; t <= 34; t += 0.125) {
    const frame = frameAt(t);
    const points = fluidCrestPoints(frame);
    const width = points.at(-1).x - points[0].x;
    assert.ok(
      width <= previousWidth + 1e-9,
      'the narrowing neck widened again',
    );
    previousWidth = width;
    for (const point of [points[0], points.at(-1)]) {
      assert.ok(
        Math.abs(
          point.y +
            frame.parent.y -
            (344 - surfaceAt(point.x + frame.parent.x, 344, frame)),
        ) < 1e-9,
      );
    }
  }
  const before = frameAt(33.9999),
    after = frameAt(34);
  const pointsBefore = fluidCrestPoints(before),
    pointsAfter = fluidCrestPoints(after);
  assert.equal(before.formation.formed, false);
  assert.equal(after.formation.formed, true);
  assert.ok(
    Math.hypot(
      pointsBefore[0].x - pointsBefore.at(-1).x,
      pointsBefore[0].y - pointsBefore.at(-1).y,
    ) < 1e-8,
  );
  for (let index = 0; index < pointsBefore.length; index++) {
    assert.ok(
      Math.hypot(
        pointsBefore[index].x +
          before.parent.x -
          pointsAfter[index].x -
          after.parent.x,
        pointsBefore[index].y +
          before.parent.y -
          pointsAfter[index].y -
          after.parent.y,
      ) < 0.01,
    );
  }
  assert.equal(
    fluidCrestOutline(after),
    bubbleOutline(
      after.parent.r,
      after.parent.wobble,
      after.motionTime,
      after.parent.seed,
      after.parent.squeeze,
    ),
  );
});

test('the open fluid cap does not cross itself as its base narrows', () => {
  const cross = (a, b, c) =>
    (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
  for (let t = 24; t < 34; t += 0.1) {
    const points = fluidCrestPoints(frameAt(t));
    for (let i = 0; i < points.length - 1; i++)
      for (let j = i + 2; j < points.length - 1; j++) {
        const [a, b, c, d] = [
          points[i],
          points[i + 1],
          points[j],
          points[j + 1],
        ];
        assert.ok(
          !(
            cross(a, b, c) * cross(a, b, d) < -1e-6 &&
            cross(c, d, a) * cross(c, d, b) < -1e-6
          ),
          `crossed open branches at ${t}`,
        );
      }
  }
});

test('the gathering bulb stays upright without a curling lip or sideways drift', () => {
  for (let t = 24; t <= 34; t += 0.25) {
    const crest = fluidCrestPoints(frameAt(t));
    for (let i = 0; i < crest.length; i++) {
      const mirror = crest[crest.length - 1 - i];
      assert.ok(Math.abs(crest[i].x + mirror.x) < 1e-9);
      assert.ok(
        Math.abs(crest[i].y - mirror.y) < 6,
        'a curled or twisted cap returned',
      );
    }
    const tip = crest.reduce((highest, point) =>
      point.y < highest.y ? point : highest,
    );
    assert.ok(Math.abs(tip.x) < 8, 'the apex drifted sideways');
    assert.equal(frameAt(t).parent.x, 300);
  }
  const neck = fluidCrestPoints(frameAt(32));
  assert.ok(neck.at(-1).x - neck[0].x < 16);
  assert.ok(
    Math.max(...neck.map((p) => p.x)) > 50,
    'the upper bulb must retain its thickness while the neck narrows',
  );
});

test('the encounter and visual reset leave expanding ripples in the shared surface', () => {
  const before = frameAt(60);
  assert.equal(before.impactRipple.opacity, 0);
  const impact = frameAt(61.5);
  const quietImpact = {
    ...impact,
    impactRipple: { ...impact.impactRipple, opacity: 0 },
  };
  const x = impact.impactRipple.x + impact.impactRipple.radius;
  assert.ok(impact.impactRipple.opacity > 0.8);
  assert.ok(
    Math.abs(
      particleSurfaceHeight(x, 344, impact) -
        particleSurfaceHeight(x, 344, quietImpact),
    ) > 6,
  );
  assert.ok(frameAt(63).impactRipple.radius > impact.impactRipple.radius);
  const returning = frameAt(86);
  for (const p of returning.daughters) {
    assert.ok(p.ringRadius > 0 && p.ringOpacity > 0);
    assert.equal(p.pop, 0);
  }
});

test('the approaching positron enters from outside and there is no extra merged particle', () => {
  for (let t = 47; t < 50; t += 0.1) {
    const incoming = frameAt(t).incoming;
    if (incoming.opacity < 1)
      assert.ok(
        incoming.x - incoming.r > 950,
        'a ghost sphere faded into view',
      );
  }
  for (let t = 49.5; t < 59.2; t += 0.1)
    assert.equal(frameAt(t).incoming.opacity, 1);
  for (let t = 0; t < 96; t += 0.25) {
    const f = frameAt(t);
    assert.equal(f.mergeBody.opacity, 0);
    assert.equal(f.daughters.length, 2);
    if (t < 60) assert.ok(f.daughters.every((p) => p.opacity === 0));
    else assert.equal(f.parent.opacity + f.incoming.opacity, 0);
  }
});

test('surface waveforms and the birth contour share their gathering profile', () => {
  for (const t of [8, 12, 18, 23.5]) {
    const frame = frameAt(t);
    for (const point of fluidCrestPoints(frame)) {
      const projected = particleSurfacePoint(
        point.x + frame.parent.x,
        344,
        frame,
      );
      assert.ok(
        Math.abs(projected.y - point.y - frame.parent.y) < 1e-9,
        'the visible water profile differs from the forming crest',
      );
    }
    const centers = wavePacketCenters(frame);
    assert.equal(centers.length, 2);
    assert.ok(centers[0] <= 300 && centers[1] >= 300);
  }
  assert.deepEqual(wavePacketCenters(frameAt(20)), [300, 300]);
  let previousLift = Infinity;
  for (let t = 24; t <= 34; t += 0.1) {
    const frame = frameAt(t);
    const lift = gatheringWaveHeight(300, 344, frame);
    assert.ok(
      lift <= previousLift + 1e-8,
      'the surface grew a second mound during pinch-off',
    );
    previousLift = lift;
    assert.equal(gatheringWaveHeight(172, 344, frame), 0);
    assert.equal(gatheringWaveHeight(428, 344, frame), 0);
    assert.ok(gatheringWaveHeight(300, 420, frame) < lift * 0.02 + 1e-9);
  }
  const after = frameAt(34);
  assert.equal(gatheringWaveHeight(300, 344, after), 0);
  const pilot = frameAt(46);
  for (const x of [200, 300, pilot.parent.x, 700])
    assert.equal(
      particleSurfacePoint(x, 344, pilot).y,
      344 - particleSurfaceHeight(x, 344, pilot),
    );
});
