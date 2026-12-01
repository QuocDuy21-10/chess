'use client';

import type { ButtonHTMLAttributes, CSSProperties, ReactNode } from 'react';
import { play } from '@/audio/audio';

// 44 px minimum in both directions, for fingers.
const base =
  'inline-flex min-h-11 items-center justify-center gap-2 rounded-md px-4 py-2 font-medium transition duration-150 ease-out active:scale-[.97] disabled:pointer-events-none disabled:opacity-45 cursor-pointer select-none';

/** Button looks, also used on links that act as buttons (the sign-in providers). */
export const BUTTON = {
  primary: `${base} border border-emerald-bright/35 bg-gradient-to-b from-emerald-bright to-emerald text-ink font-semibold shadow-glow-emerald hover:brightness-110`,
  gold: `${base} border border-gold-light/50 bg-gradient-to-b from-gold-light via-gold to-gold-deep text-ink font-semibold shadow-glow-gold hover:brightness-110`,
  secondary: `${base} border border-line/90 bg-surface-2/75 text-ivory backdrop-blur-sm hover:border-gold/50 hover:bg-surface-3/80`,
  ghost: `${base} text-muted hover:bg-surface-2/80 hover:text-ivory`,
  danger: `${base} border border-danger/50 bg-gradient-to-b from-danger to-[#b93f3a] text-ivory font-semibold shadow-glow-danger hover:brightness-110`,
} as const;

/** A raised glass card over the scene. */
export const CARD =
  'rounded-lg border border-gold/20 bg-surface/90 shadow-raised backdrop-blur-xl ring-1 ring-inset ring-white/5';

/** Text inputs. */
export const FIELD =
  'min-h-11 min-w-0 rounded-md border border-line/90 bg-ink/70 px-3 py-2 text-ivory placeholder:text-subtle transition-colors focus:border-gold/70 focus:bg-ink/90 read-only:opacity-50 aria-invalid:border-danger';

const pressed =
  'aria-pressed:border-gold aria-pressed:bg-gold/15 aria-pressed:text-gold-light aria-pressed:shadow-[inset_0_0_0_1px_rgb(201_169_97/0.35)]';

/** Small pill badge for tags, ratings, and status labels. */
export function Badge({
  children,
  tone = 'gold',
  className = '',
}: {
  children: ReactNode;
  tone?: 'gold' | 'emerald' | 'danger' | 'neutral';
  className?: string;
}) {
  const tones = {
    gold: 'border-gold/35 bg-gold/10 text-gold-light',
    emerald: 'border-emerald/45 bg-emerald/15 text-emerald-bright',
    danger: 'border-danger/45 bg-danger/15 text-danger',
    neutral: 'border-line bg-surface-2/80 text-muted',
  };
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-[0.6875rem] font-semibold tracking-wider uppercase ${tones[tone]} ${className}`}
    >
      {children}
    </span>
  );
}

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
  onClick,
  onPointerEnter,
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
      onPointerEnter={(event) => {
        play('hover');
        onPointerEnter?.(event);
      }}
      onClick={(event) => {
        play('click');
        onClick?.(event);
      }}
      className={`group relative inline-flex min-h-11 min-w-11 cursor-pointer flex-col items-center justify-center gap-0.5 rounded-md px-1.5 text-muted transition duration-150 hover:bg-surface-2/90 hover:text-ivory active:scale-95 aria-pressed:bg-gold/10 aria-pressed:text-gold-light disabled:pointer-events-none disabled:opacity-45 ${className}`}
    >
      {icon}
      {showLabel ? (
        <span className="text-[0.6875rem] leading-none font-medium">{label}</span>
      ) : (
        <span
          aria-hidden
          className="pointer-events-none absolute top-full left-1/2 z-30 mt-1.5 -translate-x-1/2 rounded-sm border border-gold/25 bg-ink/95 px-2.5 py-1 text-xs font-medium whitespace-nowrap text-ivory opacity-0 shadow-raised backdrop-blur-md transition-opacity duration-150 group-hover:opacity-100 group-focus-visible:opacity-100"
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
  hideLabel?: boolean;
  value: T;
  options: { value: T; label: ReactNode; lang?: string }[];
  onChange: (value: T) => void;
  disabled?: boolean;
  columns?: 2;
}) {
  return (
    <div role="group" aria-labelledby={props.id} className="flex flex-col gap-2">
      <span id={props.id} className={props.hideLabel ? 'sr-only' : 'text-xs font-semibold tracking-[0.12em] text-muted uppercase'}>
        {props.label}
      </span>
      <div className={`grid gap-2 ${props.columns === 2 ? 'grid-cols-2' : 'auto-cols-fr grid-flow-col'}`}>
        {props.options.map((option) => (
          <button
            key={option.value}
            lang={option.lang}
            aria-pressed={props.value === option.value}
            disabled={props.disabled}
            onPointerEnter={() => play('hover')}
            onClick={() => {
              if (props.value !== option.value) play('toggle');
              props.onChange(option.value);
            }}
            className={`${BUTTON.secondary} ${pressed} px-3 text-sm`}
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
      onClick={() => {
        play('toggle');
        onChange(!isPressed);
      }}
      className="group flex min-h-11 w-full cursor-pointer items-center justify-between gap-4 rounded-md px-2.5 text-left text-ivory transition-colors hover:bg-surface-2/70"
    >
      <span className="text-sm font-medium">{label}</span>
      <span
        aria-hidden
        className="relative h-6 w-11 shrink-0 rounded-full border border-line bg-ink/80 transition-colors duration-150 group-aria-pressed:border-emerald-bright/60 group-aria-pressed:bg-emerald"
      >
        <span className="absolute top-0.5 left-0.5 size-4.5 rounded-full bg-ivory shadow transition-transform duration-150 group-aria-pressed:translate-x-5" />
      </span>
    </button>
  );
}

/** Custom-styled native range slider with percentage readout. */
export function VolumeSlider({
  label,
  value,
  onChange,
  onCommit,
}: {
  label: string;
  value: number;
  onChange: (value: number) => void;
  onCommit?: () => void;
}) {
  const pct = Math.round(value * 100);
  const style = {
    '--attr-min': 0,
    '--attr-max': 100,
    '--control-value': pct,
  } as CSSProperties;

  return (
    <label className="flex flex-col gap-0.5 px-2.5 text-sm text-muted">
      <span className="flex items-center justify-between">
        <span className="font-medium text-ivory/90">{label}</span>
        <span className="text-xs font-semibold text-gold-light tabular-nums">{pct}%</span>
      </span>
      <input
        type="range"
        min={0}
        max={100}
        value={pct}
        aria-valuetext={`${pct}%`}
        style={style}
        onChange={(event) => onChange(Number(event.target.value) / 100)}
        onPointerUp={onCommit}
        onKeyUp={(event) => event.key !== 'Tab' && onCommit?.()}
        className="game-slider"
      />
    </label>
  );
}
