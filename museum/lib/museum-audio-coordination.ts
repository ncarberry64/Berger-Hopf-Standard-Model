import { EXHIBIT_START_EVENT } from './exhibit-navigation.ts';

type MusicAudio = Pick<HTMLAudioElement, 'volume'>;
type MusicController = {
  play: () => Promise<void>;
  restart: () => Promise<void>;
};

/** Coordinate visitor intent without restarting music when narration finishes. */
export function coordinateMuseumAudio({
  target,
  audio,
  player,
}: {
  target: EventTarget;
  audio: MusicAudio;
  player: MusicController;
}) {
  let originalVolume: number | undefined;
  const playMusic = () => {
    // Do not defer play(): mobile browsers require the original click gesture.
    void player.play().catch(() => {});
  };
  const startExhibit = (event: Event) => {
    const restart = (event as CustomEvent<{ restart?: boolean }>).detail?.restart;
    if (restart) void player.restart().catch(() => {});
    else playMusic();
  };
  const duck = () => {
    if (originalVolume !== undefined) return;
    originalVolume = audio.volume;
    audio.volume = originalVolume * 0.18;
  };
  const restoreVolume = () => {
    if (originalVolume === undefined) return;
    audio.volume = originalVolume;
    originalVolume = undefined;
    // No play() here: explicit pause, hidden tabs and suspended sessions win.
  };
  const events = [
    [EXHIBIT_START_EVENT, startExhibit],
    ['bhsm:play-music', playMusic],
    ['bhsm:narration-start', duck],
    ['bhsm:narration-end', restoreVolume],
  ] as const;
  events.forEach(([name, listener]) => target.addEventListener(name, listener));
  return () => {
    events.forEach(([name, listener]) =>
      target.removeEventListener(name, listener),
    );
    restoreVolume();
  };
}
