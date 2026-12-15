import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import {
  offerAtlasSoundtrack,
  startAtlasTour,
  tourFrame,
  sliceStarts,
  tourEnd,
} from '../lib/atlas-tour.ts';
import { announceExhibit } from '../lib/exhibit-navigation.ts';
import {
  coreFrame,
  coreRadius,
  fieldSpacing,
  surfaceRipple,
} from '../lib/atlas-surface.ts';
import {
  atlasFilms,
  encounter,
  filmCaption,
  tourCaption,
} from '../lib/atlas-motion.ts';
import {
  cluster,
  coolingSample,
  gasAt,
  neighbors,
} from '../lib/atlas-water.ts';

test('A pass covers nine slices and returns from the cosmic frame to the opening core', () => {
  assert.equal(sliceStarts.length, atlasFilms.length);
  for (const [level, start] of sliceStarts.entries()) {
    const next = sliceStarts[level + 1] ?? tourEnd;
    assert.ok(next > start);
    assert.equal(tourFrame(start).level, level);
    assert.equal(tourFrame(start).t, 0);
    assert.equal(tourFrame(next - 0.001).level, level);
    assert.ok(tourFrame(next - 0.001).t > 0.999);
    let previous = -1;
    for (let i = 0; i < 1000; i++) {
      const frame = tourFrame(start + ((next - start) * i) / 1000);
      assert.ok(frame.t > previous && frame.t <= 1);
      previous = frame.t;
    }
  }
  assert.equal(tourFrame(tourEnd + 1).t, 1);
  assert.match(filmCaption(1, 0.12), /BHSM virtual particle field/);
  assert.match(filmCaption(4, 0.67), /plasma/);
  assert.match(filmCaption(4, 0.95), /water vapor/);
  assert.match(
    filmCaption(8, 0.5),
    /every black hole connects to the same hypersphere core/,
  );
  assert.equal(tourCaption(8, 0.5), filmCaption(8, 0.5));
  assert.match(tourCaption(8, 0.86), /white sphere/);
  assert.match(tourCaption(8, 1), /tour returns to the core/);
});

test('Opening ripples curve around the white core and stop at its visible edge', () => {
  const { radius, offset } = coreFrame(0);
  assert.equal(radius, coreRadius);
  assert.match(surfaceRipple(radius, offset, 12), /Z$/);
  for (const distance of [80, 115, 145, 170]) {
    const arc = surfaceRipple(radius, offset, distance);
    const [x, y] = arc.slice(1).split(' ').map(Number);
    assert.ok(Math.abs(Math.hypot(x, y) - radius) < 1e-9);
    assert.match(arc, / A/);
  }
  assert.equal(surfaceRipple(radius, offset, 220), '');
});

test('The cosmic pre-roll carries the ripples through zero into the field view', () => {
  const start = coreFrame(0);
  const before = coreFrame(-0.00001);
  const after = coreFrame(0.00001);
  assert.ok(before.phase < start.phase && start.phase < after.phase);
  assert.ok(Math.abs(after.phase + before.phase - 2 * start.phase) < 1e-8);
  assert.equal(start.field, 0);
  const end = coreFrame(1);
  assert.equal(end.field, 1);
  assert.equal(end.height, 0.64);
  assert.equal(end.offset, 43);
  assert.equal(end.tilt, 0);
  assert.ok(Math.abs(end.phase * 3 * fieldSpacing - fieldSpacing) < 1e-9);
  assert.match(filmCaption(0, 0), /white sphere/);
  assert.match(filmCaption(0, 0.45), /ripples.*surface/);
});

function openTour(reducedMotion = false) {
  const target = new EventTarget();
  target.matchMedia = (query) => ({
    matches: reducedMotion && query === '(prefers-reduced-motion: reduce)',
  });
  const audio = {
    dataset: { exhibitMusic: 'potential' },
    paused: true,
    muted: true,
    volume: 0.7,
    currentTime: 77,
    readyState: 4,
    seeking: false,
  };
  const calls = [];
  const player = {
    pause() {
      calls.push('pause');
      audio.paused = true;
    },
    async restart() {
      calls.push('restart');
      audio.paused = false;
      audio.currentTime = 0;
    },
    async play() {
      calls.push('play');
      audio.paused = false;
    },
  };
  const release = offerAtlasSoundtrack(target, { audio, player });
  const tour = startAtlasTour(target, () => calls.push('dismiss'));
  return { target, audio, player, tour, calls, release };
}

test('Catalyst drives the whole tour through audio stalls, seeks, mute, pause and replay', () => {
  const { audio, calls, tour } = openTour();
  assert.equal(tour.sample().time, 0);
  assert.equal(tour.sample().muted, true);
  for (const [i, at] of sliceStarts.entries()) {
    audio.currentTime = at + 0.5;
    assert.equal(tour.sample().level, i);
  }
  assert.deepEqual(calls, ['restart']);
  audio.readyState = 2;
  assert.equal(tour.sample().waiting, true);
  audio.readyState = 4;
  audio.seeking = true;
  tour.seek(65);
  assert.equal(tour.sample().level, 4);
  assert.equal(audio.currentTime, 65);
  audio.seeking = false;
  tour.pause();
  tour.jump(1);
  assert.equal(tour.sample().playing, false);
  assert.equal(audio.currentTime, sliceStarts[5]);
  tour.toggleMute();
  assert.equal(audio.muted, false);
  tour.play();
  assert.equal(audio.currentTime, sliceStarts[5]);
  tour.jump(-1);
  assert.equal(audio.currentTime, sliceStarts[4]);
  tour.replay();
  assert.equal(tour.sample().time, 0);
  assert.deepEqual(calls, ['restart', 'pause', 'play', 'restart']);
  tour.close();
  assert.equal(audio.paused, true);
});

test('the tour wraps at the music cue without pausing the mobile audio element or starting a second player', () => {
  const { audio, calls, tour } = openTour();
  assert.equal(tour.sample().looping, true);
  for (let pass = 0; pass < 3; pass++) {
    audio.currentTime = tourEnd - 1;
    assert.equal(tour.sample().level, 8);
    assert.ok(audio.volume < 0.7 && audio.volume > 0);
    audio.currentTime = tourEnd + 0.015;
    const start = tour.sample();
    assert.equal(start.level, 0);
    assert.equal(start.t, 0);
    assert.equal(start.playing, true);
    assert.equal(start.ended, false);
    assert.equal(audio.currentTime, 0);
    assert.equal(audio.volume, 0.7);
    assert.equal(audio.muted, true);
  }
  assert.deepEqual(calls, ['restart']);
  tour.toggleLoop();
  assert.equal(tour.sample().looping, false);
  audio.currentTime = tourEnd + 0.01;
  assert.equal(tour.sample().ended, true);
  assert.deepEqual(calls, ['restart', 'pause']);
  tour.close();
});

test('a paused end-frame inspection does not auto-play, and visitors can replay or jump back', () => {
  const { audio, tour } = openTour();
  tour.pause();
  tour.seek(tourEnd);
  assert.equal(tour.sample().ended, true);
  assert.equal(tour.sample().playing, false);
  tour.play();
  assert.equal(tour.sample().level, 0);
  tour.seek(tourEnd - 1);
  tour.jump(-1);
  assert.equal(tour.sample().level, 7);
  assert.equal(audio.volume, 0.7);
  tour.jump(1);
  tour.jump(1);
  assert.equal(tour.sample().level, 0);
  tour.close();
});

test('reduced motion defaults to one pass, with early seeks, fade and replay available', () => {
  const { audio, calls, tour } = openTour(true);
  assert.equal(tour.sample().looping, false);
  audio.readyState = 0;
  tour.seek(68);
  assert.equal(audio.currentTime, 0);
  audio.readyState = 4;
  assert.equal(tour.sample().time, 68);
  assert.equal(audio.currentTime, 68);
  audio.currentTime = tourEnd - 1.7;
  tour.sample();
  assert.ok(audio.volume < 0.7 && audio.volume > 0);
  audio.currentTime = tourEnd + 0.02;
  assert.equal(tour.sample().ended, true);
  assert.equal(tour.sample().playing, false);
  assert.equal(audio.volume, 0.7);
  assert.deepEqual(calls, ['restart', 'pause']);
  tour.play();
  assert.equal(tour.sample().time, 0);
  assert.equal(audio.paused, false);
  tour.toggleLoop();
  audio.currentTime = tourEnd;
  assert.equal(tour.sample().level, 0);
  tour.close();
});

test('leaving the atlas cannot stop or seek the destination exhibit', () => {
  const { target, audio, tour, calls, release } = openTour();
  audio.currentTime = tourEnd - 1;
  tour.sample();
  audio.dataset.exhibitMusic = 'bhsm-lifecycle';
  announceExhibit(target, 'bhsm-lifecycle');
  tour.close();
  tour.replay();
  tour.seek(27);
  assert.deepEqual(calls, ['restart', 'dismiss']);
  assert.equal(audio.currentTime, tourEnd - 1);
  assert.equal(audio.volume, 0.7);
  assert.equal(
    startAtlasTour(target, () => {}),
    null,
  );
  release();
});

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
