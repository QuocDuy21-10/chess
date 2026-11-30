'use client';

import type { ButtonHTMLAttributes, ReactNode } from 'react';

// 44 px minimum in both directions, for fingers.
const base =
  'inline-flex min-h-11 items-center justify-center gap-2 rounded-md px-4 py-2 font-medium transition duration-150 ease-out active:scale-[.97] disabled:pointer-events-none disabled:opacity-45';

/** Button looks, also used on links that act as buttons (the sign-in providers). */
export const BUTTON = {
  primary: `${base} bg-emerald text-ivory shadow-card hover:bg-emerald-bright hover:text-ink`,
  gold: `${base} bg-gold text-ink shadow-glow-gold hover:bg-gold-light`,
  secondary: `${base} border border-line bg-surface-2/60 text-ivory hover:border-gold/40 hover:bg-surface-2`,
  ghost: `${base} text-muted hover:bg-surface-2 hover:text-ivory`,
  danger: `${base} bg-danger text-ink hover:brightness-110`,
} as const;

/** A raised glass card over the scene. */
export const CARD = 'rounded-lg border border-gold/15 bg-surface/90 shadow-card backdrop-blur-md';

/** Text inputs. */
export const FIELD =
  'min-h-11 min-w-0 rounded-md border border-line bg-ink/60 px-3 py-2 text-ivory placeholder:text-subtle focus:border-gold/60 read-only:opacity-50 aria-invalid:border-danger';

const pressed = 'aria-pressed:border-gold aria-pressed:bg-gold/10 aria-pressed:text-gold-light';

/**
 * An icon button. Without `showLabel` the label is its accessible name and a tooltip on hover and focus;
 * with it, the label is written under the icon (the phone's bottom bar).
 */
export function IconButton({
  label,
  icon,
  pressed: isPressed,
  showLabel = false,
  className = '',
  ...props
}: Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'children'> & {
  label: string;
  icon: ReactNode;
  pressed?: boolean;
  showLabel?: boolean;
}) {
  return (
    <button
      {...props}
      aria-label={showLabel ? undefined : label}
      aria-pressed={isPressed}
      className={`group relative inline-flex min-h-11 min-w-11 flex-col items-center justify-center gap-0.5 rounded-md px-1 text-muted transition duration-150 hover:bg-surface-2 hover:text-ivory active:scale-95 aria-pressed:text-gold disabled:pointer-events-none disabled:opacity-45 ${className}`}
    >
      {icon}
      {showLabel ? (
        <span className="text-[0.6875rem] leading-none">{label}</span>
      ) : (
        <span
          aria-hidden
          className="pointer-events-none absolute top-full left-1/2 z-30 mt-1 -translate-x-1/2 rounded-sm border border-line bg-ink px-2 py-1 text-xs whitespace-nowrap text-ivory opacity-0 shadow-card transition-opacity duration-150 group-hover:opacity-100 group-focus-visible:opacity-100"
        >
          {label}
        </span>
      )}
    </button>
  );
}

/** A labelled group of buttons where one is pressed: sides, strengths, times, languages. */
export function Segmented<T extends string | number>(props: {
  id: string;
  label: string;
  value: T;
  options: { value: T; label: ReactNode; lang?: string }[];
  onChange: (value: T) => void;
  disabled?: boolean;
  columns?: 2;
}) {
  return (
    <div role="group" aria-labelledby={props.id} className="flex flex-col gap-2">
      <span id={props.id} className="text-sm text-muted">
        {props.label}
      </span>
      <div className={`grid gap-2 ${props.columns === 2 ? 'grid-cols-2' : 'auto-cols-fr grid-flow-col'}`}>
        {props.options.map((option) => (
          <button
            key={option.value}
            lang={option.lang}
            aria-pressed={props.value === option.value}
            disabled={props.disabled}
            onClick={() => props.onChange(option.value)}
            className={`${BUTTON.secondary} ${pressed} px-3`}
          >
            {option.label}
          </button>
        ))}
      </div>
    </div>
  );
}

/** An on/off setting drawn as a switch. A pressed button, so assistive tech and the e2e suite read aria-pressed. */
export function Toggle({ label, pressed: isPressed, onChange }: { label: string; pressed: boolean; onChange: (value: boolean) => void }) {
  return (
    <button
      aria-pressed={isPressed}
      onClick={() => onChange(!isPressed)}
      className="group flex min-h-11 w-full items-center justify-between gap-4 rounded-md px-2 text-left text-ivory hover:bg-surface-2/60"
    >
      <span>{label}</span>
      <span aria-hidden className="relative h-6 w-11 shrink-0 rounded-full bg-line transition-colors duration-150 group-aria-pressed:bg-emerald">
        <span className="absolute top-0.5 left-0.5 size-5 rounded-full bg-ivory shadow transition-transform duration-150 group-aria-pressed:translate-x-5" />
      </span>
    </button>
  );
}
