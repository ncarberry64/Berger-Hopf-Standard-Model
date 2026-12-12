'use client';

import { createContext, Fragment, useContext, type ReactNode } from 'react';

// The deck retains each explicit visit so a newly mounted scene starts with
// fresh clocks and controls without replacing the gesture-approved audio player.
export const ExhibitRestarts = createContext<Readonly<Record<string, number>>>(
  {},
);

export function useExhibitRestart(slideId: string) {
  return useContext(ExhibitRestarts)[slideId] ?? 0;
}

export function ExhibitRestartBoundary({
  slideId,
  children,
}: {
  slideId: string;
  children: ReactNode;
}) {
  const visit = useExhibitRestart(slideId);
  return <Fragment key={visit}>{children}</Fragment>;
}
