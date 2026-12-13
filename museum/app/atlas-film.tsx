'use client';

import { useEffect, useId, useRef, useState, type ReactNode } from 'react';
import { Pause, Play, RotateCcw } from 'lucide-react';
import { atlasFilms, filmCaption } from '../lib/atlas-motion';
import { OriginBuild } from './atlas-origins';
import { ChemistryBuild } from './atlas-chemistry';
import { WaterBuild } from './atlas-condensation';
import { CosmicBuild } from './atlas-cosmos';

export function Artwork({
  level,
  t,
  uid,
}: {
  level: number;
  t: number;
  uid: string;
}) {
  const Build =
    level <= 2
      ? OriginBuild
      : level <= 4
        ? ChemistryBuild
        : level <= 6
          ? WaterBuild
          : CosmicBuild;
  return <Build level={level} t={t} uid={uid} />;
}

export function AtlasNotes({
  caption,
  children,
}: {
  caption: string;
  children: ReactNode;
}) {
  return (
    <div className="atlas-notes">
      <p className="atlas-observation" aria-live="polite">
        {caption}
      </p>
      {children}
    </div>
  );
}

// Mounted only for an open slice. The music player belongs to the exhibit,
// so local inspection, seeking and replay never select or seek its audio.
export function AtlasFilm({
  level,
  name,
  requested,
  children,
}: {
  level: number;
  name: string;
  requested: boolean;
  children: ReactNode;
}) {
  const uid = useId().replace(/[^a-z0-9_-]/gi, '');
  const { seconds, destination } = atlasFilms[level];
  const stage = useRef<HTMLDivElement>(null);
  const [running, setRunning] = useState(
    () =>
      requested ||
      (typeof window !== 'undefined' &&
        !window.matchMedia('(prefers-reduced-motion: reduce)').matches),
  );
  const [t, seek] = useState(0);
  const finished = t >= 1;
  const playing = running && !finished;
  const caption = filmCaption(level, t);
  const time = Number((t * seconds).toFixed(1));

  useEffect(() => {
    if (!playing || !stage.current) return;
    let previous: number | undefined;
    let handle = 0;
    let inView = false;
    const tick = (now: number) => {
      if (previous === undefined) previous = now;
      const elapsed = now - previous;
      if (elapsed >= 1000 / 30 - 1) {
        // Discard the time spent in background tabs and long scheduling stalls.
        if (elapsed < 500)
          seek((last) => Math.min(1, last + elapsed / (seconds * 1000)));
        previous = now;
      }
      handle = requestAnimationFrame(tick);
    };
    const sync = () => {
      cancelAnimationFrame(handle);
      previous = undefined;
      if (inView && !document.hidden) handle = requestAnimationFrame(tick);
    };
    const observer = new IntersectionObserver(([entry]) => {
      inView = entry.isIntersecting;
      sync();
    });
    observer.observe(stage.current);
    document.addEventListener('visibilitychange', sync);
    return () => {
      observer.disconnect();
      cancelAnimationFrame(handle);
      document.removeEventListener('visibilitychange', sync);
    };
  }, [playing, seconds]);

  const replay = () => {
    seek(0);
    setRunning(true);
  };
  return (
    <>
      <div className="atlas-visual">
        <div
          className="atlas-film"
          ref={stage}
          data-slice-film={level + 1}
          data-playback={finished ? 'ended' : playing ? 'playing' : 'paused'}
        >
          <svg
            viewBox="0 0 360 196"
            aria-labelledby={uid + '-title'}
            aria-describedby={uid + '-description'}
          >
            <title id={uid + '-title'}>{`${name} to ${destination}`}</title>
            <desc id={uid + '-description'}>{caption}</desc>
            <Artwork level={level} t={t} uid={uid} />
          </svg>
        </div>
        <div className="atlas-transport">
          <button
            type="button"
            aria-label={playing ? 'Pause animation' : 'Play animation'}
            onClick={finished ? replay : () => setRunning(!running)}
          >
            {playing ? (
              <Pause size={17} fill="currentColor" />
            ) : (
              <Play size={17} fill="currentColor" />
            )}
          </button>
          <input
            type="range"
            min={0}
            max={seconds}
            step={0.1}
            value={time}
            aria-label="Animation position"
            aria-valuetext={`${time} of ${seconds} seconds`}
            onChange={(event) => {
              setRunning(false);
              seek(event.target.valueAsNumber / seconds);
            }}
          />
          <span aria-hidden="true">
            {Math.floor(time)} / {seconds}s
          </span>
          <button
            type="button"
            aria-label="Replay animation"
            title="Replay animation"
            onClick={replay}
          >
            <RotateCcw size={17} />
          </button>
        </div>
      </div>
      <AtlasNotes caption={caption}>{children}</AtlasNotes>
    </>
  );
}
