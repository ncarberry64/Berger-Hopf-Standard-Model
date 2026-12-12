import test from 'node:test';
import assert from 'node:assert/strict';
import {
  announceExhibit,
  followExhibit,
  startExhibit,
  restartExhibit,
} from '../lib/exhibit-navigation.ts';
import { coordinateMuseumAudio } from '../lib/museum-audio-coordination.ts';
import { createExhibitSoundtrack } from '../lib/exhibit-soundtrack.ts';
import { manageSoundtrackSession } from '../lib/soundtrack-session.ts';
import { startSoundtrackOnInteraction } from '../lib/start-soundtrack.ts';
import { exhibitSoundtracks } from '../lib/exhibit-soundtracks.mjs';

class AudioStub extends EventTarget {
  src = '';
  paused = true;
  muted = false;
  currentTime = 0;
  played = [];
  startedAt = [];
  loads = 0;
  deferred = false;
  requests = [];
  load() {
    this.loads++;
    this.currentTime = 0;
  }
  play() {
    this.played.push(this.src);
    this.startedAt.push(this.currentTime);
    if (this.deferred)
      return new Promise((resolve, reject) => {
        this.requests.push({ resolve, reject, source: this.src });
      });
    this.start();
    return Promise.resolve();
  }
  start() {
    this.paused = false;
    this.dispatchEvent(new Event('play'));
  }
  pause() {
    if (this.paused) return;
    this.paused = true;
    this.dispatchEvent(new Event('pause'));
  }
}

function setup() {
  const state = {
    audio: new AudioStub(),
    active: true,
    playing: false,
    neededGestures: 0,
    requested: false,
  };
  state.player = createExhibitSoundtrack({
    audio: state.audio,
    isActive: () => state.active,
    onChange: (playing) => {
      state.playing = playing;
    },
    onNeedGesture: () => {
      state.neededGestures++;
    },
    onRequest: (requested) => {
      state.requested = requested;
    },
  });
  return state;
}

const settle = () => new Promise((resolve) => setImmediate(resolve));

test('initial deep links replay to late subscribers; navigation needs no hash event', () => {
  const target = new EventTarget();
  const selected = [];
  announceExhibit(target, 'other-work');
  const stop = followExhibit(target, (slideId) => selected.push(slideId));
  announceExhibit(target, 'other-work');
  announceExhibit(target, 'science-decays');
  assert.deepEqual(selected, ['other-work', 'science-decays']);
  stop();
  announceExhibit(target, 'potential');
  assert.equal(selected.length, 2);
});

test('selection waits for explicit Play and reuses the same muted player across exhibits', async () => {
  const s = setup();
  s.player.select('welcome.mp3');
  assert.deepEqual(s.audio.played, []);
  await s.player.play();
  s.audio.muted = true;
  s.player.select('discovery.mp3');
  await settle();
  assert.deepEqual(s.audio.played, ['welcome.mp3', 'discovery.mp3']);
  assert.equal(s.audio.src, 'discovery.mp3');
  assert.equal(s.audio.muted, true);
  assert.equal(s.playing, true);
  s.player.select('discovery.mp3');
  assert.equal(
    s.audio.loads,
    2,
    'duplicate navigation does not restart the track',
  );
  s.player.dispose();
});

test('denied or suspended Play stays silent through exhibit selection until explicit retry', async () => {
  const s = setup();
  s.audio.deferred = true;
  // A direct link selects its own music without a playback request.
  s.player.select('deeplink.mp3');
  s.player.select('next-exhibit.mp3');
  assert.deepEqual(s.audio.played, []);

  const blocked = s.player.play();
  s.audio.requests[0].reject(new Error('NotAllowedError'));
  await assert.rejects(blocked, /NotAllowedError/);
  s.player.select('another-exhibit.mp3');
  await settle();
  assert.deepEqual(s.audio.played, ['next-exhibit.mp3']);
  assert.equal(s.playing, false);

  s.audio.deferred = false;
  await s.player.play();
  assert.equal(s.audio.src, 'another-exhibit.mp3');
  assert.equal(s.playing, true);
  s.active = false;
  s.player.suspend();
  s.active = true;
  s.player.select('after-tab-return.mp3');
  await settle();
  assert.deepEqual(s.audio.played, ['next-exhibit.mp3', 'another-exhibit.mp3']);
  assert.equal(s.audio.paused, true);
  assert.equal(s.playing, false);

  await s.player.play();
  assert.equal(s.audio.played.at(-1), 'after-tab-return.mp3');
  assert.equal(s.playing, true);
  s.player.dispose();
});

test('manual pause and mute survive navigation and session suspension', async () => {
  const s = setup();
  s.player.select('first.mp3');
  await s.player.play();
  s.audio.muted = true;
  s.player.pause();
  s.player.select('next.mp3');
  s.player.suspend();
  assert.deepEqual(s.audio.played, ['first.mp3']);
  assert.equal(s.player.isManuallyPaused(), true);
  assert.equal(s.audio.muted, true);
  assert.equal(s.neededGestures, 0);
  await s.player.play();
  assert.deepEqual(s.audio.played, ['first.mp3', 'next.mp3']);
  s.player.dispose();
});

test('all sixteen exhibit selections retain playback and use their own recording', async () => {
  const s = setup();
  const target = new EventTarget();
  // A direct link can arrive before the soundtrack mounts.
  announceExhibit(target, exhibitSoundtracks[6].slideId);
  const stop = followExhibit(target, (slideId) => {
    s.player.select(
      exhibitSoundtracks.find((track) => track.slideId === slideId).source,
    );
  });
  await s.player.play();
  assert.equal(s.audio.src, exhibitSoundtracks[6].source);
  for (const track of exhibitSoundtracks) {
    announceExhibit(target, track.slideId);
    await settle();
    assert.equal(s.audio.src, track.source, track.slideId);
    assert.equal(s.audio.played.at(-1), track.source, track.slideId);
    assert.equal(s.playing, true, track.slideId);
  }
  s.player.pause();
  const plays = s.audio.played.length;
  for (const track of exhibitSoundtracks)
    announceExhibit(target, track.slideId);
  assert.equal(
    s.audio.played.length,
    plays,
    'navigation respects explicit Pause',
  );
  assert.equal(s.audio.src, exhibitSoundtracks.at(-1).source);
  stop();
  s.player.dispose();
});

test('Start and Exhibits select the destination before synchronous music playback', async () => {
  const s = setup();
  const target = new EventTarget();
  let selected;
  const stopFollowing = followExhibit(target, (slideId) => {
    selected = slideId;
    s.player.select(
      exhibitSoundtracks.find((track) => track.slideId === slideId).source,
    );
  });
  const stopAudio = coordinateMuseumAudio({
    target,
    audio: { volume: 0.8 },
    player: s.player,
    isLifecycleActive: () => selected === 'potential',
  });
  for (const track of exhibitSoundtracks) {
    s.player.pause();
    const previousStarts = s.audio.played.length;
    startExhibit(target, track.slideId);
    assert.equal(selected, track.slideId);
    assert.equal(s.audio.played.length, previousStarts + 1);
    assert.equal(s.audio.played.at(-1), track.source);
    assert.equal(s.requested, true, 'request is visible before the next frame');
    assert.equal(s.audio.paused, false, 'play remains within the click gesture');
    await settle();
  }
  stopAudio();
  stopFollowing();
  s.player.dispose();
});

test('Next and Previous restart every destination once at zero, retaining mute after pause', async () => {
  const s = setup();
  const target = new EventTarget();
  let selected;
  const stopFollowing = followExhibit(target, (slideId, options) => {
    selected = slideId;
    s.player.select(
      exhibitSoundtracks.find((track) => track.slideId === slideId).source,
      { resume: !options.restart },
    );
  });
  const stopAudio = coordinateMuseumAudio({
    target,
    audio: { volume: 0.8 },
    player: s.player,
    isLifecycleActive: () => selected === 'potential',
  });
  s.audio.muted = true;
  for (const track of [...exhibitSoundtracks, ...exhibitSoundtracks.toReversed()]) {
    s.audio.currentTime = 37;
    if (selected === track.slideId) s.player.pause();
    const starts = s.audio.played.length;
    restartExhibit(target, track.slideId);
    assert.equal(selected, track.slideId);
    assert.equal(s.audio.played.length, starts + 1, 'one play per navigation');
    assert.equal(s.audio.played.at(-1), track.source);
    assert.equal(s.audio.startedAt.at(-1), 0, 'rewind before gesture-approved play');
    assert.equal(s.audio.currentTime, 0);
    assert.equal(s.audio.paused, false);
    assert.equal(s.audio.muted, true);
    assert.equal(s.requested, true);
    assert.equal(s.player.isManuallyPaused(), false);
    await settle();
  }
  // Restart is deliberately different from the existing resume-only Start.
  s.audio.currentTime = 12;
  s.player.pause();
  startExhibit(target, selected);
  assert.equal(s.audio.startedAt.at(-1), 12);
  stopAudio();
  stopFollowing();
  s.player.dispose();
});

test('a same-recording restart invalidates pending playback without letting old failures stop it', async () => {
  const s = setup();
  s.audio.deferred = true;
  s.player.select('welcome.mp3');
  const obsolete = s.player.play().catch(() => {});
  s.audio.currentTime = 19;
  const restarted = s.player.restart();
  assert.equal(s.audio.currentTime, 0);
  assert.deepEqual(s.audio.startedAt, [0, 0]);
  assert.equal(s.audio.requests.length, 2);
  s.audio.requests[0].reject(new Error('Aborted previous visit'));
  await obsolete;
  assert.equal(s.requested, true);
  assert.equal(s.neededGestures, 0);
  s.audio.start();
  s.audio.requests[1].resolve();
  await restarted;
  assert.equal(s.audio.paused, false);
  assert.equal(s.playing, true);
  s.player.dispose();
});

test('restart retries a failed resource but cannot start while the museum is hidden', async () => {
  const s = setup();
  s.player.select('welcome.mp3');
  await s.player.play();
  s.audio.currentTime = 22;
  s.audio.dispatchEvent(new Event('error'));
  await s.player.restart();
  assert.equal(s.audio.loads, 2);
  assert.equal(s.audio.startedAt.at(-1), 0);
  const starts = s.audio.played.length;
  s.active = false;
  await s.player.restart();
  assert.equal(s.audio.played.length, starts);
  assert.equal(s.audio.paused, true);
  assert.equal(s.requested, false);
  s.player.dispose();
});

test('Play reloads a failed recording and a different exhibit clears the failed resource', async () => {
  const s = setup();
  s.player.select('first.mp3');
  await s.player.play();
  s.audio.dispatchEvent(new Event('error'));
  assert.equal(s.audio.paused, true);
  assert.equal(s.playing, false);
  assert.equal(s.audio.loads, 1);
  await s.player.play();
  assert.equal(
    s.audio.loads,
    2,
    'a failed media resource must be loaded again',
  );
  assert.equal(s.audio.src, 'first.mp3');
  assert.equal(s.playing, true);
  s.audio.dispatchEvent(new Event('error'));
  s.player.select('second.mp3');
  assert.equal(s.audio.loads, 3);
  await s.player.play();
  assert.equal(s.audio.loads, 3, 'select already loaded the new recording');
  assert.equal(s.audio.src, 'second.mp3');
  assert.equal(s.playing, true);
  s.player.dispose();
});

test('rapid exhibit changes ignore obsolete play rejections and completions', async () => {
  const s = setup();
  s.audio.deferred = true;
  s.player.select('first.mp3');
  const first = s.player.play().catch(() => {});
  assert.equal(s.requested, true, 'scene waits while requested audio loads');
  s.player.select('second.mp3');
  s.player.select('third.mp3');
  assert.deepEqual(s.audio.played, ['first.mp3', 'second.mp3', 'third.mp3']);
  s.audio.requests[0].reject(new Error('Aborted old source'));
  await settle();
  assert.equal(s.requested, true, 'obsolete failure cannot release the new scene');
  s.audio.start();
  s.audio.requests[2].resolve();
  await settle();
  s.audio.requests[1].resolve();
  await first;
  await settle();
  assert.equal(s.audio.src, 'third.mp3');
  assert.equal(s.audio.paused, false);
  assert.equal(s.playing, true);
  assert.equal(s.neededGestures, 0);
  s.player.dispose();
});

test('an explicit pause cancels a pending start and blocks late playback', async () => {
  const s = setup();
  s.audio.deferred = true;
  s.player.select('first.mp3');
  const pending = s.player.play();
  s.player.pause();
  assert.equal(s.requested, false, 'explicit pause releases pending media intent');
  s.player.select('second.mp3');
  s.audio.start();
  s.audio.requests[0].resolve();
  await pending;
  assert.equal(s.audio.paused, true);
  assert.equal(s.playing, false);
  assert.equal(s.audio.played.length, 1);
  s.player.dispose();
});

test('denied playback can retry, and simultaneous gesture events share a pending start', async () => {
  const s = setup();
  s.audio.deferred = true;
  s.player.select('first.mp3');
  const first = s.player.play();
  const duplicate = s.player.play();
  assert.equal(first, duplicate);
  assert.equal(s.audio.requests.length, 1);
  s.audio.requests[0].reject(new Error('NotAllowedError'));
  await assert.rejects(first, /NotAllowedError/);
  assert.equal(s.neededGestures, 1);
  s.audio.deferred = false;
  await s.player.play();
  assert.equal(s.audio.paused, false);
  s.player.dispose();
});

test('blur, hidden state, and another session cancel even a pending playback request', async () => {
  for (const event of ['blur', 'visibilitychange', 'message']) {
    const s = setup();
    s.audio.deferred = true;
    s.player.select('first.mp3');
    const windowTarget = new EventTarget();
    const documentTarget = new EventTarget();
    const channel = new EventTarget();
    channel.postMessage = () => {};
    channel.close = () => {};
    const dispose = manageSoundtrackSession({
      windowTarget,
      documentTarget,
      players: [s.audio],
      isActive: () => s.active,
      channel,
      owner: 'this-tab',
      onChange: (playing) => {
        s.playing = playing;
      },
      onBeforeSuspend: s.player.suspend,
      onSuspend: () => {},
    });
    const pending = s.player.play();
    if (event === 'message')
      channel.dispatchEvent(
        new MessageEvent('message', {
          data: { type: 'playing', owner: 'other-tab' },
        }),
      );
    else {
      s.active = false;
      (event === 'blur' ? windowTarget : documentTarget).dispatchEvent(
        new Event(event),
      );
    }
    s.active = true;
    s.player.select('second.mp3');
    s.audio.start();
    s.audio.requests[0].resolve();
    await pending;
    assert.equal(s.audio.paused, true, event);
    assert.equal(s.playing, false, event);
    assert.equal(
      s.audio.played.length,
      1,
      'return and navigation do not resume music',
    );
    assert.equal(s.neededGestures, 1);
    s.audio.deferred = false;
    await s.player.play();
    assert.equal(
      s.playing,
      true,
      'a fresh gesture can resume the current exhibit',
    );
    s.player.dispose();
    dispose();
  }
});

test('cleanup stops playback and prevents old requests from restarting sound', async () => {
  const s = setup();
  s.audio.deferred = true;
  s.player.select('first.mp3');
  const pending = s.player.play();
  s.player.dispose();
  s.player.select('second.mp3');
  s.audio.start();
  s.audio.requests[0].resolve();
  await pending;
  assert.equal(s.audio.paused, true);
  assert.equal(s.audio.src, 'first.mp3');
});

test('a late rejected play event cannot consume the gesture rearmed after suspension', async () => {
  const s = setup();
  s.audio.deferred = true;
  s.player.select('first.mp3');
  const windowTarget = new EventTarget();
  const documentTarget = new EventTarget();
  let stopGesture = () => {};
  const arm = () => {
    stopGesture();
    stopGesture = startSoundtrackOnInteraction(
      windowTarget,
      {
        get paused() {
          return s.audio.paused;
        },
        play: () => s.player.play(),
        addEventListener: s.audio.addEventListener.bind(s.audio),
        removeEventListener: s.audio.removeEventListener.bind(s.audio),
      },
      () => s.active,
    );
  };
  const dispose = manageSoundtrackSession({
    windowTarget,
    documentTarget,
    players: [s.audio],
    isActive: () => s.active,
    owner: 'this-tab',
    onChange: (playing) => {
      s.playing = playing;
    },
    onBeforeSuspend: () => {
      s.player.suspend();
      arm();
    },
    onSuspend: () => {},
  });
  arm();
  windowTarget.dispatchEvent(new Event('click'));
  s.active = false;
  windowTarget.dispatchEvent(new Event('blur'));
  s.active = true;
  s.audio.start();
  s.audio.requests[0].resolve();
  await settle();
  assert.equal(s.audio.paused, true);
  s.audio.deferred = false;
  windowTarget.dispatchEvent(new Event('click'));
  await settle();
  assert.deepEqual(s.audio.played, ['first.mp3', 'first.mp3']);
  assert.equal(s.playing, true);
  stopGesture();
  s.player.dispose();
  dispose();
});
