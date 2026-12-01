'use client';

import { m } from 'motion/react';
import { useEffect, type ReactNode } from 'react';
import { play } from '@/audio/audio';
import { EASE } from './motion';

// Defined once, so React calls it only when the dialog mounts and its cleanup only when it unmounts.
// Closing the dialog, rather than just removing it, hands keyboard focus back to where it was.
// Inside AnimatePresence the unmount waits for the panel's exit animation.
function open(dialog: HTMLDialogElement) {
  dialog.showModal();
  return () => dialog.close();
}

/**
 * A native modal <dialog>: the browser traps focus and reports Escape through onCancel.
 * `sheet` anchors it to the bottom edge as a drawer, and lets a tap on the backdrop close it.
 * The <dialog> itself is a transparent frame; the animated panel inside is what shows.
 */
export function Modal(props: { label: string; onCancel: () => void; sheet?: boolean; children: ReactNode }) {
  useEffect(() => {
    play('modalOpen');
    return () => play('modalClose');
  }, []);

  const motion = props.sheet
    ? { initial: { y: '100%' }, animate: { y: 0 }, exit: { y: '100%' } }
    : { initial: { opacity: 0, scale: 0.95, y: 8 }, animate: { opacity: 1, scale: 1, y: 0 }, exit: { opacity: 0, scale: 0.97, y: 4 } };

  return (
    <dialog
      ref={open}
      aria-label={props.label}
      onCancel={(event) => {
        event.preventDefault();
        props.onCancel();
      }}
      // A click on the backdrop lands on the dialog itself; a click on the panel lands on a child.
      onClick={(event) => {
        if (props.sheet && event.target === event.currentTarget) props.onCancel();
      }}
      className={`overflow-visible bg-transparent p-0 text-ivory backdrop:bg-ink/80 ${
        props.sheet ? 'mx-0 mt-auto mb-0 w-full max-w-none' : 'm-auto w-[min(calc(100%-2rem),28rem)]'
      }`}
    >
      <m.div
        {...motion}
        transition={{ duration: 0.25, ease: EASE }}
        className={`game-scroll relative max-h-[calc(100dvh-2rem)] overflow-y-auto border border-gold/25 bg-surface/95 shadow-raised backdrop-blur-xl ring-1 ring-inset ring-white/5 ${
          props.sheet ? 'rounded-t-xl p-4 pb-[max(1rem,env(safe-area-inset-bottom))]' : 'rounded-xl p-6'
        }`}
      >
        <div aria-hidden className="pointer-events-none absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-gold/55 to-transparent" />
        {props.children}
      </m.div>
    </dialog>
  );
}
