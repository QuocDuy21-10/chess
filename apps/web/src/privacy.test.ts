import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { expect, test } from 'vitest';
import { SESSION_MS } from '../../server/src/sessions';

// public/privacy.html is the policy Google's sign-in screen links to. What it promises must match the server.
const page = () => readFileSync(fileURLToPath(new URL('../public/privacy.html', import.meta.url)), 'utf8');

test('the privacy page says how long a sign-in lasts, as the server does, and where to ask', () => {
  const days = SESSION_MS / (24 * 60 * 60_000);
  expect(page()).toContain(`${days} days`);
  expect(page()).toContain(`${days} ngày`);
  expect(page()).toContain('mailto:quocduy37na@gmail.com');
});
