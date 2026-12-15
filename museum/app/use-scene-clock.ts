'use client';

import { useEffect, useRef, useState } from 'react';
import { slides } from '../lib/museum-slides.mjs';
import { createChapterSequence } from '../lib/chapter-cues';
import { createImpactSequence } from '../lib/impact-sequence';
import {
  createSceneTransport,
  createPhraseSequence,
  musicBeat,
  shouldWaitForSceneMusic,
  type MusicMotionMode,
} from '../lib/music-motion';

const slideSelector = slides.map(([id]) => `#${id}`).join(',');

export function useSceneClock<T extends HTMLElement = HTMLDivElement>(
  running: boolean,
  stopAt = Infinity,
  minimumVisibility = 0,
  musicMode: MusicMotionMode = 'musical',
  phraseSeconds?: number,
  chapterCues?: readonly number[],
  impactCues?: readonly number[],
  framesPerSecond = 20,
) {
  const ref = useRef<T>(null);
  const hasStarted = useRef(false);
  const [clock] = useState(() => createSceneTransport(musicMode));
  const [sequence] = useState(() =>
    phraseSeconds ? createPhraseSequence(phraseSeconds) : null,
  );
  const [chapters] = useState(() =>
    chapterCues ? createChapterSequence(chapterCues) : null,
  );
  const [impacts] = useState(() =>
    impactCues ? createImpactSequence(impactCues) : null,
  );
  const [frame, setFrame] = useState<{
    time: number;
    beat: number | null;
    phraseTime: number;
    chapter: number;
    impactTime: number;
  }>({
    time: 0,
    beat: null,
    phraseTime: 0,
    chapter: 0,
    impactTime: 0,
  });
  const rhythm = useRef<{
    beat: number;
    time: number;
    tempoBpm: number;
  } | null>(null);
  useEffect(() => {
    const scene = ref.current;
    if (!running || !scene) return;
    let visible = false;
    const film = scene.closest<HTMLElement>('[data-film-id]');
    const slideId = film?.dataset.filmId ?? scene.closest(slideSelector)?.id;
    const observer = new IntersectionObserver(
      ([entry]) => {
        visible =
          entry.isIntersecting && entry.intersectionRatio >= minimumVisibility;
        if (!visible) {
          clock.suspend();
          sequence?.suspend();
          chapters?.suspend();
          impacts?.suspend();
        }
      },
      { threshold: minimumVisibility },
    );
    observer.observe(scene);
    let request = 0;
    let paintedAt = -Infinity;
    const animate = (now: number) => {
      request = window.requestAnimationFrame(animate);
      const active =
        !!film ||
        scene.closest('.museum-deck')?.getAttribute('data-active-slide') ===
          slideId;
      if (!visible || document.hidden || !active) {
        clock.suspend();
        sequence?.suspend();
        chapters?.suspend();
        impacts?.suspend();
        scene.dataset.musicSync = 'off';
        return;
      }
      const audio = document.querySelector<HTMLAudioElement>(
        'audio[data-exhibit-music]',
      );
      // A visitor-started recording may still be loading after navigation.
      // Hold the existing choreography until this exhibit's media can drive
      // it. Independent scientific clocks join only the initial start, then
      // retain their established cadence through later music interruptions.
      if (
        shouldWaitForSceneMusic({
          mode: musicMode,
          started: hasStarted.current,
          requested: audio?.dataset.playbackRequested === 'true',
          ready: Boolean(
            audio &&
            audio.dataset.exhibitMusic === slideId &&
            !audio.paused &&
            audio.readyState >= 3 &&
            !audio.seeking,
          ),
        })
      ) {
        clock.suspend();
        sequence?.suspend();
        chapters?.suspend();
        impacts?.suspend();
        scene.dataset.musicSync = 'waiting';
        return;
      }
      hasStarted.current = true;
      const synchronized =
        musicMode !== 'independent' &&
        audio &&
        !audio.paused &&
        !audio.ended &&
        audio.readyState >= 3 &&
        audio.dataset.exhibitMusic === slideId;
      const mediaSeconds = audio?.currentTime ?? 0;
      const next = clock.tick(
        now / 1000,
        synchronized
          ? {
              slideId: slideId!,
              source: audio.currentSrc || audio.src,
              seconds: mediaSeconds,
              seeking: audio.seeking,
            }
          : undefined,
        stopAt,
      );
      const measured =
        synchronized && musicMode === 'musical'
          ? musicBeat(slideId!, mediaSeconds)
          : null;
      if (measured) rhythm.current = { ...measured, time: next };
      const beat =
        measured?.beat ??
        (rhythm.current
          ? rhythm.current.beat +
            ((next - rhythm.current.time) * rhythm.current.tempoBpm) / 60
          : null);
      const phraseTime = sequence?.tick(next, beat) ?? next;
      const chapter =
        chapters?.tick(
          next,
          synchronized
            ? {
                slideId: slideId!,
                source: audio.currentSrc || audio.src,
                seconds: mediaSeconds,
                seeking: audio.seeking,
              }
            : undefined,
        ) ?? 0;
      if (chapters && scene.dataset.cuedChapter !== String(chapter)) {
        scene.dataset.cuedChapter = String(chapter);
        if (synchronized)
          scene.dataset.chapterChangedAt = mediaSeconds.toFixed(4);
        else delete scene.dataset.chapterChangedAt;
      }
      const impactTime =
        impacts?.tick(
          next,
          synchronized
            ? {
                slideId: slideId!,
                source: audio.currentSrc || audio.src,
                seconds: mediaSeconds,
                seeking: audio.seeking,
              }
            : undefined,
        ) ?? next;
      if (impacts) {
        const last = Number(scene.dataset.impactSequenceTime ?? 0);
        if (last % 8 < 1.4 && impactTime % 8 >= 1.4 && synchronized)
          scene.dataset.collisionAt = mediaSeconds.toFixed(4);
        scene.dataset.impactSequenceTime = impactTime.toFixed(4);
      }
      scene.dataset.musicSync = synchronized ? 'on' : 'off';
      scene.dataset.sceneTime = next.toFixed(4);
      if (sequence) scene.dataset.phraseTime = phraseTime.toFixed(4);
      if (beat !== null) scene.dataset.musicBeat = beat.toFixed(4);
      // Beat and note-cued chapters render on every display frame. Ambient diagrams
      // default to 20 fps; an individual scene can request a higher render cadence.
      if (
        beat !== null ||
        chapters !== null ||
        impacts !== null ||
        now - paintedAt >= 1000 / Math.max(1, Math.min(60, framesPerSecond)) ||
        next >= stopAt
      ) {
        setFrame({ time: next, beat, phraseTime, chapter, impactTime });
        paintedAt = now;
      }
      if (next >= stopAt) window.cancelAnimationFrame(request);
    };
    request = window.requestAnimationFrame(animate);
    return () => {
      observer.disconnect();
      window.cancelAnimationFrame(request);
      clock.suspend();
      sequence?.suspend();
      chapters?.suspend();
      impacts?.suspend();
      scene.dataset.musicSync = 'off';
    };
  }, [
    running,
    stopAt,
    minimumVisibility,
    framesPerSecond,
    musicMode,
    clock,
    sequence,
    chapters,
    impacts,
  ]);
  function restartSequence() {
    sequence?.restart();
    setFrame((previous) => ({ ...previous, phraseTime: 0 }));
  }
  function restartChapters() {
    chapters?.restart();
    setFrame((previous) => ({ ...previous, chapter: 0 }));
  }
  function restartImpacts() {
    impacts?.restart();
    setFrame((previous) => ({ ...previous, impactTime: 0 }));
  }
  return { ref, ...frame, restartSequence, restartChapters, restartImpacts };
}
