export const EASE = [0.22, 1, 0.36, 1] as const; // the `--ease-out` token

/** Props for one line of a staggered entrance: fade in and rise 16 px, `step` beats after the first. */
export const rise = (step: number) => ({
  initial: { opacity: 0, y: 16 },
  animate: { opacity: 1, y: 0 },
  transition: { duration: 0.5, ease: EASE, delay: 0.08 * step },
});
