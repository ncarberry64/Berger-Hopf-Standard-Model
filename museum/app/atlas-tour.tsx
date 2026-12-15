'use client';

import { useEffect, useId, useState, type CSSProperties } from 'react';
import {
  Pause,
  Play,
  Repeat,
  RotateCcw,
  Volume2,
  VolumeX,
  X,
} from 'lucide-react';
import { atlasFilms, tourCaption, smooth } from '../lib/atlas-motion';
import {
  sliceStarts,
  tourEnd,
  tourFrame,
  type AtlasTourSession,
} from '../lib/atlas-tour';
import { Artwork } from './atlas-film';
import { CosmicBuild } from './atlas-cosmos';

type Frame = ReturnType<typeof tourFrame>;
type Slice = { name: string; color: string };

function clock(seconds: number) {
  return (
    Math.floor(seconds / 60) +
    ':' +
    String(Math.floor(seconds % 60)).padStart(2, '0')
  );
}

// The water, field and cosmic scenes share their boundary frames. At the
// other two cuts, follow the first family into a proton and carry hydrogen's
// element tile into its position on the table.
function Sequence({ frame, uid }: { frame: Frame; uid: string }) {
  const { level, t, elapsed } = frame;
  if (level === 8) {
    // Pre-roll the core's orbit at its opening speed. At the seam, its
    // position and velocity meet the first frame of the next pass.
    const preRoll = (frame.time - tourEnd) / sliceStarts[1];
    return (
      <CosmicBuild
        level={level}
        t={t}
        uid={uid + '-sky'}
        core={
          <g opacity={1}>
            <Artwork level={0} t={preRoll} uid={uid + '-now'} />
          </g>
        }
      />
    );
  }
  const blend = level === 2 || level === 3 ? smooth(elapsed, 0, 1.5) : 1;
  const zoom =
    level === 2
      ? `translate(${65 + 67 * blend} ${60 + 38 * blend}) scale(${1 + 1.45 * blend}) translate(-65 -60)`
      : `translate(${284 - 261.25 * blend} ${98 - 80 * blend}) scale(${1 - 0.81 * blend}) translate(-284 -98)`;
  return (
    <>
      <g opacity={blend}>
        <Artwork level={level} t={t} uid={uid + '-now'} />
      </g>
      {blend < 1 && (
        <g opacity={1 - smooth(blend, 0.35, 1)} transform={zoom}>
          <Artwork level={level - 1} t={1} uid={uid + '-last'} />
        </g>
      )}
    </>
  );
}

// Cinema owns its audio, navigation and transport. This single pass only
// reads the time it is given, including seeks and holds during buffering.
export function AtlasCinema({ time }: { time: number }) {
  const uid = useId().replace(/[^a-z0-9_-]/gi, '');
  const frame = tourFrame(time);
  const { level, t } = frame;
  const name = atlasFilms.at(level - 1)!.destination;
  return (
    <div className="atlas-cinema" data-slice-film={level + 1}>
      <svg
        viewBox="0 0 360 196"
        aria-labelledby={uid + '-title'}
        aria-describedby={uid + '-caption'}
      >
        <title id={uid + '-title'}>{name}</title>
        <Sequence frame={frame} uid={uid} />
      </svg>
      <p id={uid + '-caption'}>
        <strong>{name}</strong> · {tourCaption(level, t)}
      </p>
    </div>
  );
}

export function AtlasTour({
  session,
  layers,
  exit,
}: {
  session: AtlasTourSession;
  layers: readonly Slice[];
  exit: () => void;
}) {
  const uid = useId().replace(/[^a-z0-9_-]/gi, '');
  const [frame, paint] = useState(() => session.sample());
  const { level, t, time, playing, muted, waiting, ended, failed, looping } =
    frame;
  const layer = layers[level];
  const caption = tourCaption(level, t);

  useEffect(() => {
    let request = 0;
    let previous = -Infinity;
    const tick = (now: number) => {
      if (now - previous >= 32) {
        previous = now;
        const next = session.sample();
        paint((last) =>
          next.time === last.time &&
          next.looping === last.looping &&
          next.muted === last.muted &&
          next.playing === last.playing &&
          next.failed === last.failed &&
          next.waiting === last.waiting
            ? last
            : next,
        );
      }
      request = requestAnimationFrame(tick);
    };
    request = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(request);
  }, [session]);

  return (
    <div
      className="tour-screen"
      style={{ '--slice-color': layer.color } as CSSProperties}
    >
      <header>
        <div className="tour-heading" aria-live="polite" aria-atomic="true">
          <p>SLICE {String(level + 1).padStart(2, '0')} / 09</p>
          <h2 id="atlas-tour-title">{layer.name}</h2>
        </div>
        <span className="tour-credit">Catalyst · Scott Buckley</span>
        <button
          type="button"
          className="tour-loop"
          aria-label="Loop tour"
          aria-pressed={looping}
          title={
            looping
              ? 'Loop on · Stop after this pass'
              : 'Loop off · Repeat all nine slices'
          }
          onClick={session.toggleLoop}
        >
          <Repeat size={18} aria-hidden="true" />
          <span>Loop {looping ? 'on' : 'off'}</span>
        </button>
        <button
          type="button"
          aria-label={muted ? 'Unmute tour music' : 'Mute tour music'}
          aria-pressed={muted}
          onClick={session.toggleMute}
        >
          {muted ? <VolumeX size={19} /> : <Volume2 size={19} />}
        </button>
        <button type="button" aria-label="Close atlas tour" onClick={exit}>
          <X size={21} />
        </button>
      </header>
      <div
        className="tour-art"
        data-slice-film={level + 1}
        data-playback={
          ended
            ? 'ended'
            : failed
              ? 'failed'
              : waiting
                ? 'waiting'
                : playing
                  ? 'playing'
                  : 'paused'
        }
      >
        <svg
          viewBox="0 0 360 196"
          aria-labelledby={uid + '-title'}
          aria-describedby={uid + '-caption'}
        >
          <title id={uid + '-title'}>{layer.name}</title>
          <Sequence frame={frame} uid={uid} />
        </svg>
      </div>
      <p className="tour-caption" id={uid + '-caption'} aria-live="polite">
        {failed
          ? 'The music could not start. Press Play to retry the tour.'
          : caption}
      </p>
      <div className="tour-transport">
        <button
          type="button"
          className="tour-play"
          aria-label={playing ? 'Pause tour' : 'Play tour'}
          onClick={playing ? session.pause : session.play}
        >
          {playing ? (
            <Pause size={18} fill="currentColor" />
          ) : (
            <Play size={18} fill="currentColor" />
          )}
        </button>
        <div className="tour-track">
          <input
            type="range"
            min={0}
            max={tourEnd}
            step={0.01}
            aria-label="Tour position"
            aria-valuetext={`${layer.name}, ${Math.floor(time)} of ${Math.ceil(tourEnd)} seconds`}
            value={Number(time.toFixed(2))}
            onChange={(event) => {
              session.seek(event.target.valueAsNumber);
              paint(session.sample());
            }}
          />
          <div className="tour-markers" aria-hidden="true">
            {sliceStarts.map((start, i) => (
              <i
                key={start}
                style={{
                  width:
                    (100 * ((sliceStarts[i + 1] ?? tourEnd) - start)) /
                      tourEnd +
                    '%',
                  background: layers[i].color,
                  opacity: i === level ? 1 : 0.32,
                }}
              />
            ))}
          </div>
        </div>
        <span className="tour-time" aria-hidden="true">
          {waiting ? 'Loading…' : clock(ended ? Math.ceil(tourEnd) : time)}{' '}
          <span>/ {clock(Math.ceil(tourEnd))}</span>
        </span>
        <button
          type="button"
          aria-label="Replay tour"
          title="Replay tour"
          onClick={session.replay}
        >
          <RotateCcw size={17} />
        </button>
      </div>
      <div className="tour-navigation">
        <button
          type="button"
          disabled={level === 0}
          onClick={() => session.jump(-1)}
        >
          ← Previous slice
        </button>
        <span className="tour-next">
          {ended
            ? 'Tour complete'
            : level === 8
              ? looping
                ? 'Next · Hypersphere core'
                : 'Final slice'
              : 'Next · ' + layers[level + 1].name}
        </span>
        <button type="button" onClick={() => session.jump(1)}>
          {level === 8 ? 'Play again ↺' : 'Next slice →'}
        </button>
      </div>
    </div>
  );
}
