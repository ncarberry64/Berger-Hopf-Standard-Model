import script from './cinema-script.json' with { type: 'json' };
import { slides } from './museum-slides.mjs';
import type { createExhibitSoundtrack } from './exhibit-soundtrack';

export const cinemaEvent = 'bhsm:start-cinema';
export type CinemaDock = {
  audio: HTMLAudioElement;
  player: ReturnType<typeof createExhibitSoundtrack>;
};
export const chapters = slides.map(([id, title]) => {
  const entry = script[id as keyof typeof script];
  return {
    id,
    title,
    seconds: entry.seconds,
    lines: entry.lines.map((line, i) => ({
      ...line,
      src: `./learn/cinema/${id}-${i}.mp3`,
    })),
  };
});
export const duration = chapters.reduce(
  (sum, chapter) => sum + chapter.seconds,
  0,
);
export function cinemaFrame(index: number, time: number) {
  const chapter = chapters[index];
  const elapsed = Math.max(0, Math.min(time, chapter.seconds));
  const cue = chapter.lines.findLast((line) => line.at <= elapsed)!;
  const total =
    chapters.slice(0, index).reduce((sum, c) => sum + c.seconds, 0) + elapsed;
  const end = elapsed >= chapter.seconds;
  return {
    cue,
    elapsed,
    total,
    end,
    finished: end && index === chapters.length - 1,
    fade: Math.min(1, elapsed / 0.55, (chapter.seconds - elapsed) / 0.8),
  };
}

// Music is the only clock. Decoded voice clips can enter mid-sentence if a
// slow connection recovers, and resume at the correct word after a pause.
export function cinemaVoice(context: AudioContext) {
  const clips = new Map<string, AudioBuffer>();
  let source: AudioBufferSourceNode | undefined;
  let offset = 0;
  let active = '';
  let disposed = false;
  let generation = 0;
  function stop() {
    source?.stop();
    source?.disconnect();
    source = undefined;
    active = '';
  }
  return {
    async prepare(index: number) {
      const current = ++generation;
      const chapter = chapters[index];
      clips.clear();
      stop();
      await Promise.all(
        chapter.lines.map(async ({ src }) => {
          const r = await fetch(src);
          if (!r.ok) throw new Error('Narration unavailable');
          const buffer = await context.decodeAudioData(await r.arrayBuffer());
          if (!disposed && current === generation) clips.set(src, buffer);
        }),
      );
    },
    sync(clip: string, position: number) {
      const buffer = clips.get(clip);
      if (
        !buffer ||
        position < 0 ||
        position >= buffer.duration ||
        context.state !== 'running'
      ) {
        stop();
        return false;
      }
      if (
        active !== clip ||
        Math.abs(context.currentTime - offset - position) > 0.16
      ) {
        stop();
        active = clip;
        source = context.createBufferSource();
        source.buffer = buffer;
        source.connect(context.destination);
        offset = context.currentTime - position;
        source.start(0, position);
      }
      return true;
    },
    stop,
    resume: () => context.resume(),
    close() {
      disposed = true;
      stop();
      clips.clear();
      void context.close();
    },
  };
}
