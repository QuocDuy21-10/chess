import { useSyncExternalStore } from 'react';

const subscribe = (onChange: () => void) => {
  document.addEventListener('fullscreenchange', onChange);
  return () => document.removeEventListener('fullscreenchange', onChange);
};
const never = () => () => {};

/** Whether the page is full screen, and whether it can be (iPhone Safari, for one, cannot). */
export function useFullscreen() {
  const active = useSyncExternalStore(subscribe, () => document.fullscreenElement !== null, () => false);
  const supported = useSyncExternalStore(never, () => document.fullscreenEnabled === true, () => false);
  const toggle = () =>
    void (active ? document.exitFullscreen() : document.documentElement.requestFullscreen()).catch(() => {
      // refused (no user gesture, or a policy): the page simply stays as it is
    });
  return { active, supported, toggle };
}
