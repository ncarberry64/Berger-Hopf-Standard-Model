import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { deeper } from '../lib/atlas-links.ts';
import { sliceStarts, tourEnd } from '../lib/atlas-tour.ts';
import { chapters, cinemaFrame, cinemaVoice, duration } from '../lib/cinema.ts';
import { exhibitSoundtracks } from '../lib/exhibit-soundtracks.mjs';
import { slides } from '../lib/museum-slides.mjs';

test('Cinema follows the deck in order with exactly one matching score per exhibit', () => {
  assert.deepEqual(
    chapters.map(({ id, title }) => [id, title]),
    slides,
  );
  const ids = chapters.map(({ id }) => id);
  assert.equal(new Set(ids).size, chapters.length);
  assert.deepEqual(
    exhibitSoundtracks.map(({ slideId }) => slideId),
    ids,
  );
  for (const [i, chapter] of chapters.entries()) {
    assert.ok(
      chapter.seconds > 0 &&
        chapter.seconds < exhibitSoundtracks[i].durationSeconds,
      chapter.id,
    );
  }
  assert.equal(chapters[0].id, 'potential');
  assert.equal(chapters[0].seconds, tourEnd);
  assert.deepEqual(
    chapters[0].lines.map(({ at }) => at),
    sliceStarts,
  );
});

test('Every atlas slice offers distinct links to other exhibits in the deck', () => {
  const destinations = new Set(slides.map(([id]) => id));
  destinations.delete('potential');
  assert.equal(deeper.length, sliceStarts.length);
  for (const [i, links] of deeper.entries()) {
    assert.ok(links.length > 0, 'slice ' + (i + 1));
    assert.equal(new Set(links).size, links.length);
    for (const id of links) assert.ok(destinations.has(id), id);
  }
});

test('Cinema uses the music position for captions, fades, chapter boundaries and the final frame', () => {
  let total = 0;
  for (const [i, { seconds, lines }] of chapters.entries()) {
    const start = cinemaFrame(i, -1);
    assert.equal(start.elapsed, 0);
    assert.equal(start.total, total);
    assert.equal(start.fade, 0);
    assert.equal(lines[0].at, 0);
    for (const [j, cue] of lines.entries()) {
      if (j) assert.equal(cinemaFrame(i, cue.at - 0.001).cue, lines[j - 1]);
      const frame = cinemaFrame(i, cue.at);
      assert.equal(frame.cue, cue);
      assert.equal(frame.total, total + cue.at);
      assert.equal(frame.end, false);
    }
    assert.equal(cinemaFrame(i, seconds / 2).fade, 1);
    assert.equal(cinemaFrame(i, seconds - 0.001).end, false);
    total += seconds;
    const end = cinemaFrame(i, seconds);
    assert.equal(end.end, true);
    assert.equal(end.finished, i === chapters.length - 1);
    assert.equal(end.total, total);
    assert.equal(end.fade, 0);
    assert.deepEqual(cinemaFrame(i, seconds + 1), end);
  }
  assert.equal(total, duration);
});

test('The narration manifest matches each local recording, in cue order, without overlap', () => {
  const root = new URL('../public/learn/cinema/', import.meta.url);
  const { clips } = JSON.parse(
    readFileSync(new URL('credits.json', root), 'utf8'),
  );
  let index = 0;
  for (const chapter of chapters) {
    for (const [i, cue] of chapter.lines.entries()) {
      const file = chapter.id + '-' + i + '.mp3';
      const clip = clips[index++];
      assert.equal(clip.file, file);
      assert.equal(cue.src, './learn/cinema/' + file);
      assert.ok(cue.text.trim(), file);
      const end = chapter.lines[i + 1]?.at ?? chapter.seconds;
      assert.ok(clip.duration > 0 && cue.at + clip.duration <= end, file);
      const bytes = readFileSync(new URL(file, root));
      assert.equal(
        createHash('sha256').update(bytes).digest('hex'),
        clip.sha256,
        file,
      );
    }
  }
  assert.equal(index, clips.length);
});

test('Narration resumes at the music offset after loading, pause, stall, seek or a chapter change', async (t) => {
  t.mock.method(globalThis, 'fetch', async () => new Response('clip'));
  const starts = [];
  let connected = 0;
  const clock = {
    currentTime: 0,
    state: 'running',
    destination: {},
    async decodeAudioData() {
      return { duration: 6 };
    },
    createBufferSource() {
      return {
        connect() {
          connected++;
        },
        start(when, offset) {
          assert.equal(connected, 1);
          assert.equal(when, 0);
          starts.push(offset);
        },
        stop() {},
        disconnect() {
          connected--;
        },
      };
    },
    async resume() {
      this.state = 'running';
    },
    async close() {
      this.state = 'closed';
    },
  };
  const voice = cinemaVoice(clock);
  const clip = chapters[0].lines[0].src;
  const loading = voice.prepare(0);
  assert.equal(voice.sync(clip, 0), false);
  await loading;
  clock.currentTime = 1;
  assert.equal(voice.sync(clip, 1), true);
  clock.currentTime = 1.52;
  assert.ok(voice.sync(clip, 1.5));
  assert.deepEqual(starts, [1]);
  voice.stop();
  voice.stop();
  assert.equal(connected, 0);
  clock.currentTime = 10;
  assert.ok(voice.sync(clip, 1.5));
  clock.state = 'suspended';
  assert.equal(voice.sync(clip, 2), false);
  assert.equal(connected, 0);
  await voice.resume();
  assert.ok(voice.sync(clip, 2));
  assert.ok(voice.sync(clip, 4.5));
  assert.deepEqual(starts, [1, 1.5, 2, 4.5]);
  assert.equal(voice.sync(clip, 6), false);
  assert.equal(connected, 0);
  assert.ok(voice.sync(clip, 0));
  await voice.prepare(1);
  assert.equal(connected, 0);
  assert.equal(voice.sync(clip, 0), false);
  assert.ok(voice.sync(chapters[1].lines[0].src, 0));
  voice.close();
  assert.equal(connected, 0);
  assert.equal(clock.state, 'closed');
});
