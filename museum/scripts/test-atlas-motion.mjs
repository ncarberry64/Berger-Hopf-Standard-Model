import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { atlasFilms, encounter, filmCaption } from '../lib/atlas-motion.ts';
import {
  cluster,
  coolingSample,
  gasAt,
  neighbors,
} from '../lib/atlas-water.ts';

test('every atlas slice has timed captions and points to the next slice, including the return to the core', () => {
  const source = readFileSync(
    new URL('../app/bhsm-scale-slices.tsx', import.meta.url),
    'utf8',
  );
  const names = Array.from(
    source.matchAll(/^    name: '([^']+)',/gm),
    (match) => match[1],
  ).slice(0, 9);
  assert.equal(names.length, 9);
  assert.equal(atlasFilms.length, 9);
  for (const [index, film] of atlasFilms.entries()) {
    assert.equal(film.destination, names[(index + 1) % names.length]);
    assert.ok(film.seconds > 0);
    assert.ok(film.cues.length >= 3);
    assert.equal(film.cues[0][0], 0);
    let last = -1;
    for (const [start, text] of film.cues) {
      assert.ok(start > last && start < 1);
      assert.equal(filmCaption(index, start), text);
      last = start;
    }
    assert.equal(filmCaption(index, 1), film.cues.at(-1)[1]);
  }
});

test('the same nine water molecules enter the cooling scene and stay distinct as they gather', () => {
  const positions = (points) =>
    points.map(({ x, y, angle }) => [x, y, angle]).sort((a, b) => a[0] - b[0]);
  assert.deepEqual(positions(gasAt(0)), positions(coolingSample(0)));
  let previous = coolingSample(0);
  for (let k = 1; k <= 775; k++) {
    const points = coolingSample(k / 1000);
    assert.equal(points.length, 9);
    for (const [i, p] of points.entries()) {
      const last = previous[i];
      assert.ok(Math.hypot(p.x - last.x, p.y - last.y) < 2);
      assert.ok(Math.abs(p.angle - last.angle) < 2);
      for (const q of points.slice(0, i))
        assert.ok(Math.hypot(p.x - q.x, p.y - q.y) > 30);
    }
    previous = points;
  }
  const width = (points) =>
    Math.max(...points.map((p) => p.x)) - Math.min(...points.map((p) => p.x));
  assert.ok(width(previous) < width(gasAt(0)) / 3);
});

test('the four highlighted neighbors are exactly the target at the start of Inertia', () => {
  const end = coolingSample(1);
  assert.equal(new Set(neighbors).size, 4);
  for (const [i, index] of neighbors.entries()) {
    assert.equal(end[index].x, encounter(0).cluster + cluster[i].x);
    assert.equal(end[index].y, 98 + cluster[i].y);
    assert.equal((end[index].angle - cluster[i].angle + 720) % 360, 0);
  }
});

test('both outcomes use the same incoming motion and conserve momentum, while capture redistributes kinetic energy', () => {
  const kinetic = ({ speed, bulkSpeed }) =>
    (speed ** 2 + 4 * bulkSpeed ** 2) / 2;
  const incoming = encounter(0);
  const retry = encounter(0.338);
  assert.ok(Math.abs(incoming.single - retry.single) < 1e-9);
  assert.equal(incoming.cluster, retry.cluster);
  for (const t of [0.162, 0.5]) {
    const before = encounter(t - 1e-8);
    const hit = encounter(t);
    assert.ok(Math.abs(before.single - hit.single) < 1e-4);
    assert.equal(before.cluster, hit.cluster);
    assert.equal(hit.speed + 4 * hit.bulkSpeed, 5);
    assert.equal(
      Math.abs(hit.speed - before.speed),
      4 * Math.abs(hit.bulkSpeed - before.bulkSpeed),
    );
  }
  const rebound = encounter(0.25);
  const capture = encounter(0.64);
  assert.ok(rebound.speed < 0);
  assert.equal(kinetic(rebound), kinetic(incoming));
  assert.equal(capture.speed, capture.bulkSpeed);
  assert.equal(capture.speed, incoming.speed / 5);
  assert.equal(kinetic(capture), kinetic(incoming) / 5);
  const separation = (t) => encounter(t).cluster - encounter(t).single;
  assert.equal(separation(0.5), separation(0.7));
});
