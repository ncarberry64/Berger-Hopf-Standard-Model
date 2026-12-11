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

test('the faster 21-second loop preserves seven stages and joins without a seam', () => {
  assert.equal(PARTICLE_CYCLE_SECONDS, 21);
  assert.equal(particleCyclePhases[0].start, 0);
  assert.equal(particleCyclePhases.at(-1).end, PARTICLE_CYCLE_SECONDS);
  for (let i = 1; i < particleCyclePhases.length; i++)
    assert.equal(particleCyclePhases[i - 1].end, particleCyclePhases[i].start);
  for (const name of ['Separation', 'Collision']) {
    const phase = particleCyclePhases.find((p) => p.name === name);
    assert.ok(phase.end - phase.start >= 3);
  }
  assert.deepEqual(particleCycleFrame(21), particleCycleFrame(0));
  assert.equal(particleCycleFrame(5.5).phase.name, 'Separation');
  assert.equal(particleCycleFrame(12.5).phase.name, 'Collision');
  assert.equal(particleCycleFrame(19.5).phase.name, 'Return');
  for (const x of [50, 300, 550, 900])
    for (const y of [185, 300, 344, 420, 450]) {
      assert.ok(Math.abs(surfaceAt(x, y, 95.9999) - surfaceAt(x, y, 0)) < 0.01);
      const height = particleSurfaceHeight(x, y, 0);
      const before = (height - particleSurfaceHeight(x, y, -0.001)) / 0.001;
      const after = (particleSurfaceHeight(x, y, 0.001) - height) / 0.001;
      assert.ok(
        Math.abs(before - after) < 0.05,
        'water velocity jumped at the loop seam',
      );
    }
});

test('water keeps visibly flowing across the full plane throughout every phase', () => {
  const columns = [80, 240, 410, 590, 770, 950];
  for (let seconds = 0; seconds < PARTICLE_CYCLE_SECONDS; seconds += 0.25) {
    const before = particleCycleFrame(seconds);
    const after = particleCycleFrame(seconds + 0.2);
    for (const depth of [185, 245, 310, 385, 450]) {
      const displacement = columns.map(
        (x) =>
          particleSurfaceHeight(x, depth, after) -
          particleSurfaceHeight(x, depth, before),
      );
      const rms = Math.sqrt(
        displacement.reduce((sum, distance) => sum + distance ** 2, 0) /
          columns.length,
      );
      assert.ok(
        rms > 0.4,
        `water became still during ${before.phase.name} at ${seconds}s, depth ${depth}`,
      );
    }
  }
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

test('particles stay on the water except for the brief birth pinch-off', () => {
  for (let t = 0; t < 96; t += 0.25) {
    const frame = frameAt(t);
    for (const b of bodies(frame).filter((b) => b.opacity > 0.001)) {
      const bottom =
        b.y +
        bubbleBottomExtent(b.r, b.wobble, frame.motionTime, b.seed, b.squeeze);
      assert.ok(
        Math.abs(bottom + b.lift - b.contactY) < 1e-9,
        'unexpected separation from the water at ' + t,
      );
      if (b.lift > 0) {
        assert.equal(b, frame.parent);
        assert.ok(t >= 31 && t < 37 && b.lift <= 6);
      }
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
  assert.equal(frameAt(30).parent.lift, 0);
  assert.equal(frameAt(34).parent.lift, 6);
  assert.ok(frameAt(35.5).parent.lift > 0);
  assert.equal(frameAt(37).parent.lift, 0);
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
  assert.equal(vertex.parent.opacity, 1);
  assert.equal(vertex.incoming.opacity, 1);
  assert.ok(vertex.parent.ruptureProgress > 0.4);
  assert.ok(vertex.parent.ruptureProgress < 0.6);
  assert.ok(vertex.parent.squeeze < -0.2);
  assert.equal(vertex.eventReveal, 0);
  assert.equal(vertex.encounterOpacity, 1);
  assert.equal(vertex.daughters.length, 2);
  assert.ok(
    vertex.daughters.every(
      (p) => p.x === 600 && p.surfaceY === 344 && p.opacity === 0,
    ),
  );
  assert.ok(frameAt(62).daughters[0].r < frameAt(64).daughters[0].r);
  assert.equal(frameAt(66).daughters[0].r, 32);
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

test('unstable daughter envelopes open and pop separately into surface waves', () => {
  const visible = frameAt(80);
  assert.ok(visible.daughters.every((p) => p.wobble > 0.14 && p.r >= 30));
  assert.notEqual(visible.daughters[0].squeeze, visible.daughters[1].squeeze);
  for (let i = 0; i < 2; i++) {
    const start = visible.daughters[i].popAt * PARTICLE_CYCLE_RATE;
    const opening = frameAt(start + 1.8).daughters[i];
    const popped = frameAt(start + 3).daughters[i];
    assert.equal(
      opening.opacity,
      1,
      'the opening must show before the shell fades',
    );
    assert.ok(opening.ruptureProgress > 0.4 && opening.ruptureProgress < 0.6);
    assert.ok(opening.ruptureOpacity > 0.9);
    assert.ok(opening.squeeze < -0.3 && opening.r > 24);
    assert.ok(opening.ringOpacity > 0.8);
    assert.equal(popped.ruptureProgress, 1);
    assert.equal(popped.opacity, 0);
    assert.ok(popped.ringRadius > opening.ringRadius);
    if (i === 0) assert.equal(frameAt(start + 3).daughters[1].opacity, 1);
  }
  assert.equal(frameAt(94).eventReset, 1);
  assert.equal(collisionEvent.measuredEvent, false);
  assert.equal(collisionEvent.bhsmPrediction, false);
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

test('the upright neck narrows, retracts and joins the briefly separated closed membrane', () => {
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
      const separation =
        344 -
        surfaceAt(point.x + frame.parent.x, 344, frame) -
        point.y -
        frame.parent.y;
      if (t <= 33.4) assert.ok(Math.abs(separation) < 1e-9);
      else assert.ok(separation >= 0 && separation <= 6 + 1e-9);
      if (t <= 33.4) {
        const waterline = particleSurfacePoint(
          point.x + frame.parent.x,
          344,
          frame,
        );
        assert.ok(
          Math.abs(waterline.y - point.y - frame.parent.y) < 1e-8,
          'the remaining gathering wave must not leave a step at a narrowing foot',
        );
      }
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

test('the crest has a rounded bulb above a narrower attached neck before recoil', () => {
  const frame = frameAt(31);
  const points = fluidCrestPoints(frame);
  const neckWidth = points.at(-1).x - points[0].x;
  const bulbWidth =
    Math.max(...points.map((p) => p.x)) - Math.min(...points.map((p) => p.x));
  assert.ok(neckWidth < bulbWidth * 0.45, 'the cap must round before neck release');
  assert.ok(bulbWidth > frame.parent.r * 1.95);
  assert.equal(frame.parent.lift, 0, 'the gathering crest must not float away');
  for (const end of [points[0], points.at(-1)]) {
    const surface = 344 - surfaceAt(frame.parent.x + end.x, 344, frame);
    assert.ok(Math.abs(frame.parent.y + end.y - surface) < 1e-9);
  }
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
        // Flowing water moves the two shoulders slightly without curling the cap.
        Math.abs(crest[i].y - mirror.y) < 8,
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

test('pinch-off, collision and daughter pops drive the shared surface waves', () => {
  const before = frameAt(59);
  assert.equal(before.impactRipple.opacity, 0);
  const impact = frameAt(60.5);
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
    ) > 18,
  );
  assert.ok(frameAt(63).impactRipple.radius > impact.impactRipple.radius);
  const train = frameAt(62);
  const quietTrain = {
    ...train,
    impactRipple: { ...train.impactRipple, opacity: 0 },
  };
  for (const offset of [0, 38, 76]) {
    const waveX = train.impactRipple.x + train.impactRipple.radius - offset;
    assert.ok(
      surfaceAt(waveX, 344, train) - surfaceAt(waveX, 344, quietTrain) > 5,
      'the collision must leave trailing water waves behind its leading front',
    );
  }
  const pinch = frameAt(35);
  const quietPinch = {
    ...pinch,
    formation: {
      ...pinch.formation,
      pinchRipple: { ...pinch.formation.pinchRipple, opacity: 0 },
    },
  };
  const pinchX = 300 + pinch.formation.pinchRipple.radius;
  assert.ok(
    Math.abs(
      surfaceAt(pinchX, 344, pinch) - surfaceAt(pinchX, 344, quietPinch),
    ) > 4,
  );
  for (const [i, t] of [
    [0, 85],
    [1, 91],
  ]) {
    const returning = frameAt(t);
    const p = returning.daughters[i];
    const quiet = {
      ...returning,
      daughters: returning.daughters.map((d, index) =>
        index === i ? { ...d, ringOpacity: 0 } : d,
      ),
    };
    assert.ok(p.ringRadius > 0 && p.ringOpacity > 0.8);
    assert.ok(
      Math.abs(
        surfaceAt(p.x + p.ringRadius, p.surfaceY, returning) -
          surfaceAt(p.x + p.ringRadius, p.surfaceY, quiet),
      ) > 16,
    );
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
    if (t <= 61.2) assert.ok(f.daughters.every((p) => p.opacity === 0));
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
