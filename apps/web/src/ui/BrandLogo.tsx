import { useId } from 'react';
import { useT } from './i18n';

/**
 * The CrownClash emblem (a king's crown over crossed blades) paired with the display wordmark.
 */
export function BrandLogo({ showWordmark = true, className = '' }: { showWordmark?: boolean; className?: string }) {
  const t = useT();
  const uid = useId();
  const goldId = `${uid}-gold`;
  const emeraldId = `${uid}-emerald`;

  return (
    <span className={`inline-flex items-center gap-2.5 select-none ${className}`}>
      <svg
        viewBox="0 0 64 64"
        fill="none"
        aria-hidden="true"
        className="size-8 shrink-0 drop-shadow-[0_2px_10px_rgba(201,169,97,0.3)]"
      >
        <defs>
          <linearGradient id={goldId} x1="12" y1="10" x2="52" y2="54" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#f3ede0" />
            <stop offset="30%" stopColor="#e6cf94" />
            <stop offset="70%" stopColor="#c9a961" />
            <stop offset="100%" stopColor="#8c7340" />
          </linearGradient>
          <linearGradient id={emeraldId} x1="32" y1="30" x2="32" y2="38" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#2fa37b" />
            <stop offset="100%" stopColor="#0f3d2e" />
          </linearGradient>
        </defs>

        <rect x="2" y="2" width="60" height="60" rx="14" fill="#090d14" stroke={`url(#${goldId})`} strokeOpacity="0.45" strokeWidth="1.5" />

        {/* Crossed blades */}
        <g stroke={`url(#${goldId})`} strokeLinecap="round" strokeLinejoin="round">
          <path d="M16 16L44 44" strokeWidth="2.8" />
          <path d="M14 14L19 16L16 19Z" fill={`url(#${goldId})`} strokeWidth="0.75" />
          <path d="M41 47L47 41" strokeWidth="2.2" />
          <path d="M45 45L49 49" strokeWidth="2.8" />

          <path d="M48 16L20 44" strokeWidth="2.8" />
          <path d="M50 14L48 19L45 16Z" fill={`url(#${goldId})`} strokeWidth="0.75" />
          <path d="M23 47L17 41" strokeWidth="2.2" />
          <path d="M19 45L15 49" strokeWidth="2.8" />
        </g>

        {/* Dark halo separating crown from blades */}
        <path
          d="M15.5 25L23.5 31.5L32 18L40.5 31.5L48.5 25L45 43H19L15.5 25Z"
          fill="#090d14"
          stroke="#090d14"
          strokeWidth="3"
          strokeLinejoin="round"
        />

        {/* King crown */}
        <path
          d="M16.5 25.5L24.25 32L32 19L39.75 32L47.5 25.5L44.5 42H19.5L16.5 25.5Z"
          fill={`url(#${goldId})`}
          stroke="#f3ede0"
          strokeOpacity="0.35"
          strokeWidth="0.6"
          strokeLinejoin="round"
        />
        <rect x="19" y="44" width="26" height="3" rx="1.25" fill={`url(#${goldId})`} />

        <circle cx="16.25" cy="24" r="1.75" fill="#e6cf94" />
        <circle cx="47.75" cy="24" r="1.75" fill="#e6cf94" />
        <path d="M32 13.25L33.75 15.75L32 18.25L30.25 15.75Z" fill="#f3ede0" />
        <path d="M32 30.5L34.75 33.75L32 37L29.25 33.75Z" fill={`url(#${emeraldId})`} stroke="#e6cf94" strokeWidth="0.6" />
      </svg>

      {showWordmark && (
        <span className="font-display text-2xl font-bold tracking-wide text-gold-light">
          {t.title}
        </span>
      )}
    </span>
  );
}
