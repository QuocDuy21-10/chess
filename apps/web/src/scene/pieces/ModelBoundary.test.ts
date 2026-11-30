import { expect, test } from 'vitest';
import { ModelBoundary } from './ModelBoundary';

const props = (resetKey: string) => ({ resetKey, fallback: null, children: null });

test('a failed model is forgotten when the piece changes model, and only then', () => {
  const failed = { failed: true, key: '/models/rook-4.glb' };
  expect(ModelBoundary.getDerivedStateFromProps(props('/models/rook-4.glb'), failed)).toBeNull();
  expect(ModelBoundary.getDerivedStateFromProps(props('/models/egypt/rook-1.glb'), failed)).toEqual({
    failed: false,
    key: '/models/egypt/rook-1.glb',
  });
});

test('a failure is caught as a failure', () => {
  expect(ModelBoundary.getDerivedStateFromError()).toEqual({ failed: true });
});
