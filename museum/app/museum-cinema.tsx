'use client';

import { useEffect, useRef, useState, type RefObject } from 'react';
import {
  Maximize,
  Minimize,
  Pause,
  Play,
  RotateCcw,
  SkipBack,
  SkipForward,
  Volume2,
  VolumeX,
  Speech,
  X,
} from 'lucide-react';
import {
  chapters,
  cinemaEvent,
  cinemaFrame,
  cinemaVoice,
  duration,
  type CinemaDock,
} from '../lib/cinema';
import { exhibitSoundtracks } from '../lib/exhibit-soundtracks.mjs';
import { CinemaScene } from './cinema-scenes';

type Session = {
  dock: CinemaDock;
  voice?: ReturnType<typeof cinemaVoice>;
  volume: number;
  index: number;
  requested: boolean;
  speaking: boolean;
  revision: number;
  finished: boolean;
};
const stamp = (s: number) =>
  Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0');

function dispose(session: Session) {
  session.voice?.close();
  const { audio, player } = session.dock;
  player.pause();
  audio.volume = session.volume;
  // The dock kept its original selection throughout the screening.
  const original = exhibitSoundtracks.find(
    (track) => track.slideId === 'potential',
  )!;
  audio.dataset.exhibitMusic = original.slideId;
  player.select(original.source, { resume: false });
}

export function MuseumCinema({
  dock,
  onActive,
  onExit,
}: {
  dock: RefObject<CinemaDock | null>;
  onActive: (active: boolean) => void;
  onExit: (exhibit?: string) => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const presentation = useRef<HTMLDivElement>(null);
  const session = useRef<Session | null>(null);
  const [frame, setFrame] = useState(() => cinemaFrame(0, 0));
  const [index, setIndex] = useState(0);
  const [visit, setVisit] = useState(0);
  const [status, setStatus] = useState<
    'playing' | 'loading' | 'paused' | 'error' | 'ended'
  >('loading');
  const [spoken, setSpoken] = useState(true);
  const [voiceError, setVoiceError] = useState(false);
  const [muted, setMuted] = useState(false);
  const [full, setFull] = useState(false);
  const [fullSupported, setFullSupported] = useState(false);
  const [expanded, setExpanded] = useState(false);
  const chapter = chapters[index];

  function request(s: Session, restart: boolean) {
    const { audio, player } = s.dock;
    s.requested = true;
    s.finished = false;
    setStatus('loading');
    const revision = ++s.revision;
    void s.voice?.resume().catch(() => setVoiceError(true));
    void (restart ? player.restart() : player.play()).catch(() => {
      if (session.current !== s || s.revision !== revision) return;
      s.requested = false;
      s.voice?.stop();
      setStatus('error');
    });
    audio.volume = 0;
  }
  function visitChapter(i: number) {
    const s = session.current;
    if (!s || !chapters[i]) return;
    const { player, audio } = s.dock;
    const track = exhibitSoundtracks[i];
    s.index = i;
    setIndex(i);
    setVisit((v) => v + 1);
    setFrame(cinemaFrame(i, 0));
    setVoiceError(!s.voice);
    void s.voice?.prepare(i).catch(() => {
      if (session.current === s && s.index === i) setVoiceError(true);
    });
    audio.dataset.exhibitMusic = track.slideId;
    player.select(track.source, { resume: false });
    request(s, true);
  }
  function toggle() {
    const s = session.current;
    if (!s) return;
    if (s.finished) {
      visitChapter(0);
      return;
    }
    if (!s.requested) {
      request(s, false);
      return;
    }
    s.requested = false;
    s.revision++;
    s.dock.player.pause();
    s.voice?.stop();
    setStatus('paused');
  }
  function leave(explore = false) {
    const s = session.current;
    if (!s) return;
    session.current = null;
    dispose(s);
    if (document.fullscreenElement === presentation.current)
      void document.exitFullscreen().catch(() => {});
    dialog.current?.close();
    setExpanded(false);
    onExit(explore ? chapters[s.index].id : undefined);
  }
  useEffect(() => {
    let requestId = 0;
    let last = -Infinity;
    const screen = dialog.current!;
    function tick(now: number) {
      const s = session.current;
      if (!s) return;
      requestId = requestAnimationFrame(tick);
      if (!s.requested || now - last < 32) return;
      last = now;
      const { audio, player } = s.dock;
      if (
        audio.error ||
        audio.dataset.playbackRequested === 'false' ||
        document.hidden
      ) {
        s.requested = false;
        s.voice?.stop();
        player.pause();
        setStatus(audio.error ? 'error' : 'paused');
        return;
      }
      if (audio.paused || audio.readyState < 3 || audio.seeking) {
        s.voice?.stop();
        setStatus('loading');
        return;
      }
      const next = cinemaFrame(s.index, audio.currentTime);
      if (next.end) {
        if (!next.finished) {
          visitChapter(s.index + 1);
          return;
        }
        s.finished = true;
        s.requested = false;
        player.pause();
        s.voice?.stop();
        audio.volume = s.volume;
        setStatus('ended');
        setFrame(next);
        return;
      }
      setStatus('playing');
      // Let the music fade in and give the first syllable room to load.
      const talking =
        s.speaking &&
        s.voice?.sync(next.cue.src, next.elapsed - next.cue.at - 0.45);
      const target = next.fade * s.volume * (talking ? 0.19 : 0.75);
      audio.volume += 0.32 * (target - audio.volume);
      setFrame(next);
    }
    function open() {
      if (!dock.current || session.current) return;
      const { audio } = dock.current;
      let voice;
      try {
        voice = cinemaVoice(new AudioContext());
      } catch {
        /* Text always follows the score. */
      }
      session.current = {
        dock: dock.current,
        voice,
        volume: audio.volume,
        index: 0,
        requested: true,
        speaking: !!voice,
        revision: 0,
        finished: false,
      };
      setSpoken(!!voice);
      setMuted(audio.muted);
      setFullSupported(
        document.fullscreenEnabled &&
          typeof screen.requestFullscreen === 'function',
      );
      onActive(true);
      screen.showModal();
      setExpanded(true);
      visitChapter(0);
      requestId = requestAnimationFrame(tick);
    }
    function changeFull() {
      setFull(
        !!document.fullscreenElement &&
          document.fullscreenElement === presentation.current,
      );
    }
    function silence() {
      const s = session.current;
      if (document.hidden && s?.requested) {
        s.requested = false;
        s.revision++;
        s.voice?.stop();
        s.dock.player.pause();
        setStatus('paused');
      }
    }
    window.addEventListener(cinemaEvent, open);
    document.addEventListener('fullscreenchange', changeFull);
    document.addEventListener('visibilitychange', silence);
    return () => {
      cancelAnimationFrame(requestId);
      window.removeEventListener(cinemaEvent, open);
      document.removeEventListener('fullscreenchange', changeFull);
      document.removeEventListener('visibilitychange', silence);
      if (session.current) dispose(session.current);
      session.current = null;
    };
  }, [dock, onActive]);

  const running = status === 'playing' || status === 'loading';
  return (
    <dialog
      id="museum-cinema"
      ref={dialog}
      className="museum-cinema"
      aria-label="Museum Cinema"
      onCancel={(e) => {
        e.preventDefault();
        leave();
      }}
      onClose={() => leave()}
      onKeyDown={(e) => {
        if (e.target instanceof HTMLSelectElement) return;
        if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
          e.preventDefault();
          visitChapter(index + (e.key === 'ArrowLeft' ? -1 : 1));
        }
        if (e.key === ' ' && !(e.target instanceof HTMLButtonElement)) {
          e.preventDefault();
          toggle();
        }
      }}
    >
      {expanded && (
        <div className="cinema-screen" ref={presentation}>
          <header>
            <label>
              <span>
                Museum Cinema · {String(index + 1).padStart(2, '0')} /{' '}
                {chapters.length}
              </span>
              <select
                value={index}
                aria-label="Cinema chapter"
                onChange={(e) => visitChapter(Number(e.target.value))}
              >
                {chapters.map(({ id, title }, i) => (
                  <option value={i} key={id}>
                    {title}
                  </option>
                ))}
              </select>
            </label>
            <button
              type="button"
              className="cinema-visit"
              onClick={() => leave(true)}
            >
              Open exhibit ↗
            </button>
            {fullSupported && (
              <button
                type="button"
                aria-label={full ? 'Exit fullscreen' : 'Enter fullscreen'}
                onClick={() =>
                  void (
                    full
                      ? document.exitFullscreen()
                      : presentation.current!.requestFullscreen()
                  ).catch(() => setFullSupported(false))
                }
              >
                {full ? <Minimize /> : <Maximize />}
              </button>
            )}
            <button
              type="button"
              onClick={() => leave()}
              aria-label="Close Museum Cinema"
            >
              <X />
            </button>
          </header>
          <div className="cinema-stage">
            <div
              key={visit}
              className="cinema-art"
              data-film-id={chapter.id}
              inert
              style={{ opacity: status === 'playing' ? frame.fade : 1 }}
            >
              <CinemaScene
                id={chapter.id}
                time={frame.elapsed}
                playing={status === 'playing'}
              />
            </div>
            {status !== 'playing' && (
              <div className="cinema-hold">
                <button
                  type="button"
                  onClick={toggle}
                  aria-label={running ? 'Stop loading' : 'Play from screen'}
                >
                  {status === 'loading'
                    ? 'Loading music · Pause'
                    : status === 'ended'
                      ? 'Watch again'
                      : status === 'error'
                        ? 'Music unavailable · Retry'
                        : 'Resume Cinema'}
                </button>
              </div>
            )}
          </div>
          <div className="cinema-caption">
            <p>{frame.cue.text}</p>
          </div>
          <div className="cinema-footer">
            <div className="cinema-reel" aria-hidden="true">
              {chapters.map((c, i) => (
                <i key={c.id} style={{ flex: c.seconds }}>
                  <b
                    style={{
                      width:
                        (i === index
                          ? (100 * frame.elapsed) / c.seconds
                          : i < index
                            ? 100
                            : 0) + '%',
                    }}
                  />
                </i>
              ))}
            </div>
            <div className="cinema-controls">
              <div className="cinema-time">
                {stamp(frame.total)} / {stamp(duration)}
              </div>
              <div>
                <button
                  type="button"
                  disabled={index === 0}
                  aria-label="Previous chapter"
                  onClick={() => visitChapter(index - 1)}
                >
                  <SkipBack />
                </button>
                <button
                  type="button"
                  className="cinema-toggle"
                  aria-label={
                    running
                      ? 'Pause Cinema'
                      : status === 'ended'
                        ? 'Watch again'
                        : 'Resume Cinema'
                  }
                  onClick={toggle}
                >
                  {running ? (
                    <Pause />
                  ) : status === 'ended' ? (
                    <RotateCcw />
                  ) : (
                    <Play />
                  )}
                </button>
                <button
                  type="button"
                  aria-label="Next chapter"
                  disabled={index === chapters.length - 1}
                  onClick={() => visitChapter(index + 1)}
                >
                  <SkipForward />
                </button>
              </div>
              <div>
                <button
                  type="button"
                  aria-label="Restart chapter"
                  onClick={() => visitChapter(index)}
                >
                  <RotateCcw />
                </button>
                <button
                  type="button"
                  aria-label="Narration"
                  title="Narration"
                  aria-pressed={spoken}
                  onClick={() => {
                    const s = session.current;
                    if (!s) return;
                    if (!s.voice) {
                      setVoiceError(true);
                      return;
                    }
                    s.speaking = !s.speaking;
                    if (!s.speaking) s.voice.stop();
                    else void s.voice.resume().catch(() => setVoiceError(true));
                    setSpoken(s.speaking);
                  }}
                >
                  <Speech />
                </button>
                <button
                  type="button"
                  aria-label={
                    muted ? 'Unmute Cinema music' : 'Mute Cinema music'
                  }
                  onClick={() => {
                    const s = session.current;
                    if (!s) return;
                    s.dock.audio.muted = !s.dock.audio.muted;
                    setMuted(s.dock.audio.muted);
                  }}
                >
                  {muted ? <VolumeX /> : <Volume2 />}
                </button>
              </div>
            </div>
            <div className="cinema-credit">
              <a
                href="./soundtrack-credits.html"
                target="_blank"
                rel="noreferrer"
              >
                {exhibitSoundtracks[index].title} · Scott Buckley ↗
              </a>
              <span>
                {voiceError
                  ? 'Narration unavailable · Captions on'
                  : spoken
                    ? 'Andrew · AI narration'
                    : 'Narration off'}
              </span>
            </div>
          </div>
        </div>
      )}
    </dialog>
  );
}
