import { expect, test } from 'vitest';
import { CIV_IDS, DEFAULT_CIV, isCivId } from './civs.ts';

test('the default is a shipped civilization, and ids are unique', () => {
  expect(CIV_IDS).toContain(DEFAULT_CIV);
  expect(new Set(CIV_IDS).size).toBe(CIV_IDS.length);
});

test('isCivId accepts the shipped ids and nothing else', () => {
  for (const id of CIV_IDS) expect(isCivId(id)).toBe(true);
  for (const value of ['atlantis', '', 'MEDIEVAL', 'constructor', 1, null, undefined, {}]) {
    expect(isCivId(value), String(value)).toBe(false);
  }
});
