type Player = Pick<
  HTMLAudioElement,
  | 'src'
  | 'currentTime'
  | 'paused'
  | 'play'
  | 'pause'
  | 'load'
  | 'addEventListener'
  | 'removeEventListener'
>;

// One element retains mobile playback permission and mute state. A revision
// makes old play() completions harmless after navigation, pause or suspension.
export function createExhibitSoundtrack({
  audio,
  isActive,
  onChange,
  onNeedGesture,
  onRequest,
}: {
  audio: Player;
  isActive: () => boolean;
  onChange: (playing: boolean) => void;
  onNeedGesture: () => void;
  onRequest?: (requested: boolean) => void;
}) {
  let disposed = false;
  let manuallyPaused = false;
  let requested = false;
  let revision = 0;
  let source = '';
  let pending: Promise<void> | undefined;
  let reloadOnPlay = false;

  function request(value: boolean) {
    requested = value;
    onRequest?.(value);
  }

  function stop() {
    revision++;
    pending = undefined;
    request(false);
    audio.pause();
    onChange(false);
  }

  function suspend() {
    if (disposed) return;
    stop();
    if (!manuallyPaused) onNeedGesture();
  }

  function attempt(): Promise<void> {
    if (disposed || manuallyPaused || !isActive()) return Promise.resolve();
    request(true);
    if (pending) return pending;
    const attemptRevision = ++revision;
    let result: Promise<void>;
    try {
      // Keep this call synchronous with the visitor's gesture.
      result = audio.play();
    } catch (error) {
      result = Promise.reject(error);
    }
    const attemptResult = result.then(
      () => {
        if (disposed || !requested || manuallyPaused || !isActive())
          audio.pause();
        if (attemptRevision === revision) pending = undefined;
      },
      (error: unknown) => {
        if (attemptRevision === revision && !disposed) {
          pending = undefined;
          request(false);
          onChange(false);
          if (!manuallyPaused) onNeedGesture();
        }
        throw error;
      },
    );
    pending = attemptResult;
    return attemptResult;
  }

  const onPlay = () => {
    if (disposed || !requested || manuallyPaused || !isActive()) {
      audio.pause();
      onChange(false);
      return;
    }
    onChange(true);
  };
  const onPause = () => onChange(false);
  const onError = () => {
    reloadOnPlay = true;
    suspend();
  };
  audio.addEventListener('play', onPlay);
  audio.addEventListener('pause', onPause);
  audio.addEventListener('error', onError);

  return {
    select(nextSource: string, options: { resume?: boolean } = {}) {
      if (disposed || source === nextSource) return;
      const resume =
        options.resume !== false && requested && !manuallyPaused && isActive();
      stop();
      source = nextSource;
      reloadOnPlay = false;
      audio.src = nextSource;
      audio.load();
      if (resume) void attempt().catch(() => {});
    },
    play() {
      if (disposed) return Promise.resolve();
      manuallyPaused = false;
      // A media error leaves the element in a failed resource state. A new
      // visitor Play retries that recording instead of reusing its failure.
      if (reloadOnPlay) {
        reloadOnPlay = false;
        audio.load();
      }
      return attempt();
    },
    restart() {
      if (disposed) return Promise.resolve();
      // Invalidate a pending start before rewinding the same gesture-approved
      // element. Its mute/volume and mobile playback permission are retained.
      stop();
      manuallyPaused = false;
      if (reloadOnPlay) {
        reloadOnPlay = false;
        audio.load();
      } else {
        try {
          audio.currentTime = 0;
        } catch {
          // Some media implementations cannot seek before metadata exists.
          // Reloading the selected source also guarantees an opening at zero.
          audio.load();
        }
      }
      return attempt();
    },
    pause() {
      manuallyPaused = true;
      stop();
    },
    suspend,
    isManuallyPaused: () => manuallyPaused,
    dispose() {
      disposed = true;
      stop();
      audio.removeEventListener('play', onPlay);
      audio.removeEventListener('pause', onPause);
      audio.removeEventListener('error', onError);
    },
  };
}
