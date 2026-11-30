'use client';

import { m } from 'motion/react';
import type { ReactNode } from 'react';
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
  const motion = props.sheet
    ? { initial: { y: '100%' }, animate: { y: 0 }, exit: { y: '100%' } }
    : { initial: { opacity: 0, scale: 0.96 }, animate: { opacity: 1, scale: 1 }, exit: { opacity: 0, scale: 0.98 } };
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
      className={`overflow-visible bg-transparent p-0 text-ivory backdrop:bg-ink/70 backdrop:backdrop-blur-sm ${
        props.sheet ? 'mx-0 mt-auto mb-0 w-full max-w-none' : 'm-auto w-[min(calc(100%-2rem),28rem)]'
      }`}
    >
      <m.div
        {...motion}
        transition={{ duration: 0.25, ease: EASE }}
        className={`max-h-[calc(100dvh-2rem)] overflow-y-auto border border-gold/20 bg-surface shadow-raised ${
          props.sheet ? 'rounded-t-lg p-4 pb-[max(1rem,env(safe-area-inset-bottom))]' : 'rounded-lg p-6'
        }`}
      >
        {props.children}
      </m.div>
    </dialog>
  );
}
