import type { Metadata, Viewport } from 'next';
import { Cormorant_Garamond, Inter } from 'next/font/google';
import type { ReactNode } from 'react';
import './globals.css';

// Downloaded at build and served from this site: no request to Google, and the CSP's font-src 'self' holds.
const display = Cormorant_Garamond({
  subsets: ['latin', 'vietnamese'],
  weight: ['600', '700'],
  variable: '--font-cormorant',
  display: 'swap',
});
const sans = Inter({ subsets: ['latin', 'vietnamese'], variable: '--font-inter', display: 'swap' });

export const metadata: Metadata = {
  title: {
    default: 'CrownClash — 3D Combat Chess',
    template: '%s · CrownClash',
  },
  applicationName: 'CrownClash',
  description: '3D chess where every capture is a duel between living armies.',
  openGraph: {
    title: 'CrownClash — 3D Combat Chess',
    description: '3D chess where every capture is a duel between living armies.',
    siteName: 'CrownClash',
    type: 'website',
  },
};

// `cover` lets the page reach under a phone's notch and home bar; the HUD pads itself with env(safe-area-inset-*).
export const viewport: Viewport = {
  width: 'device-width',
  initialScale: 1,
  viewportFit: 'cover',
  themeColor: '#090D14', // the `ink` token: the browser's bar matches the page
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className={`${display.variable} ${sans.variable}`}>
      <body>{children}</body>
    </html>
  );
}
