import { EXHIBIT_CHANGE_EVENT } from './exhibit-navigation.ts';
import { ramp, smooth } from './atlas-motion.ts';

// Seconds in Scott Buckley's Catalyst. The first movement runs from the
// opening to the change of texture at 2:18.77. These are editorial marks
// on this recording, not a claim that its tempo is perfectly uniform.
export const sliceStarts = [
  0, 13.55, 26.07, 38.59, 51.11, 71.98, 88.68, 109.55, 122.07,
] as const;
export const tourEnd = 138.77;
export const tourEvent = 'bhsm:atlas-tour';

export function tourFrame(seconds: number) {
  const time = Math.max(0, Math.min(tourEnd, seconds));
  const level = sliceStarts.findLastIndex((at) => time >= at);
  const from = sliceStarts[level];
  const to = sliceStarts[level + 1] ?? tourEnd;
  const fraction = ramp(time, from, to);
  // Place the two contacts on beats 6 and 20 of the collision passage,
  // keeping both approaches at the same speed as each other.
  const t =
    level !== 6
      ? fraction
      : fraction < 0.15
        ? (0.162 * fraction) / 0.15
        : fraction < 0.35
          ? 0.162 + ((0.338 - 0.162) * (fraction - 0.15)) / 0.2
          : fraction < 0.5
            ? 0.338 + (0.162 * (fraction - 0.35)) / 0.15
            : fraction;
  return { level, t, time, elapsed: time - from };
}

type Audio = Pick<
  HTMLAudioElement,
  | 'currentTime'
  | 'muted'
  | 'volume'
  | 'paused'
  | 'error'
  | 'readyState'
  | 'seeking'
  | 'dataset'
>;
type Player = {
  play: () => Promise<void>;
  restart: () => Promise<void>;
  pause: () => void;
};
type Source = { audio: Audio; player: Player };

// Keep the dock's one gesture-approved element. Restarting the exhibit
// itself would remount the atlas and discard its open dialog.
export function offerAtlasSoundtrack(target: EventTarget, source: Source) {
  const offer = (event: Event) => {
    if (source.audio.dataset.exhibitMusic === 'potential')
      (event as CustomEvent<{ source?: Source }>).detail.source = source;
  };
  target.addEventListener(tourEvent, offer);
  return () => target.removeEventListener(tourEvent, offer);
}

export function startAtlasTour(target: EventTarget, dismiss: () => void) {
  const request = new CustomEvent<{ source?: Source }>(tourEvent, {
    detail: {},
  });
  target.dispatchEvent(request);
  if (!request.detail.source) return null;
  const { audio, player } = request.detail.source;
  const initialVolume = audio.volume;
  // Play All is an explicit gesture, even with reduced motion. In that
  // setting, require a separate opt-in before starting another pass.
  let looping = !(
    'matchMedia' in target &&
    typeof target.matchMedia === 'function' &&
    target.matchMedia('(prefers-reduced-motion: reduce)').matches
  );
  let closed = false;
  let revision = 0;
  let failed = false;
  let time = 0;
  let pendingSeek: number | undefined;
  let fading = false;
  const ownsAudio = () => !closed && audio.dataset.exhibitMusic === 'potential';

  function resetVolume() {
    if (fading) audio.volume = initialVolume;
    fading = false;
  }
  function close(stop = true) {
    if (closed) return;
    if (stop && ownsAudio()) player.pause();
    closed = true;
    revision++;
    resetVolume();
    target.removeEventListener(EXHIBIT_CHANGE_EVENT, leave);
  }
  function leave(event: Event) {
    const detail = (
      event as CustomEvent<{ slideId: string; restart?: boolean }>
    ).detail;
    if (detail.slideId === 'potential' && !detail.restart) return;
    // A new exhibit already owns the music. Never stop its start request.
    close(false);
    dismiss();
  }
  function run(restart = false) {
    if (!ownsAudio()) return;
    const id = ++revision;
    failed = false;
    if (restart) {
      pendingSeek = undefined;
      time = 0;
      resetVolume();
    }
    const attempt = restart ? player.restart() : player.play();
    void attempt.catch(() => {
      if (!closed && revision === id) failed = true;
    });
  }
  function pause() {
    if (!ownsAudio()) return;
    revision++;
    player.pause();
  }
  function seek(to: number) {
    if (!ownsAudio()) return;
    time = Math.min(tourEnd, Math.max(0, to));
    if (time === tourEnd) {
      if (looping && !audio.paused && !failed && !audio.error) time = 0;
      else pause();
    }
    // Mobile media can report HAVE_NOTHING until the first play request.
    pendingSeek = time;
    if (audio.readyState > 0) {
      audio.currentTime = time;
      pendingSeek = undefined;
    }
    if (time === 0 || time === tourEnd) resetVolume();
  }
  function sample() {
    if (ownsAudio()) {
      if (pendingSeek !== undefined && audio.readyState > 0) seek(pendingSeek);
      if (
        time < tourEnd &&
        pendingSeek === undefined &&
        !audio.seeking &&
        audio.readyState > 0
      ) {
        time = Math.max(0, Math.min(tourEnd, audio.currentTime));
        if (time === tourEnd) {
          // Seek on the already-playing element. Calling play() again at
          // the seam can open a gesture prompt on mobile.
          seek(tourEnd);
        } else if (time > tourEnd - 3.5) {
          fading = true;
          audio.volume =
            initialVolume * (1 - smooth(time, tourEnd - 3.5, tourEnd));
        } else resetVolume();
      }
    }
    const ended = time >= tourEnd;
    const playing = !ended && !audio.paused && !failed;
    const waiting = playing && (audio.seeking || audio.readyState < 3);
    return {
      ...tourFrame(time),
      looping,
      ended,
      playing,
      waiting,
      failed: failed || Boolean(audio.error),
      muted: audio.muted,
    };
  }
  function jump(delta: -1 | 1) {
    const { level, ended } = sample();
    const index = level + delta;
    if (index < 0) return;
    if (index >= sliceStarts.length) run(true);
    else {
      seek(sliceStarts[index]);
      if (ended) run();
    }
  }
  target.addEventListener(EXHIBIT_CHANGE_EVENT, leave);
  run(true);
  return {
    sample,
    jump,
    seek,
    pause,
    play: () => run(time >= tourEnd || failed || Boolean(audio.error)),
    replay: () => run(true),
    toggleLoop: () => {
      if (ownsAudio()) looping = !looping;
    },
    toggleMute: () => {
      if (ownsAudio()) audio.muted = !audio.muted;
    },
    close,
  };
}
export type AtlasTourSession = NonNullable<ReturnType<typeof startAtlasTour>>;
