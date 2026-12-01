import { Component, type ReactNode } from 'react';

interface Props {
  resetKey: string; // the model's URL: a new one is a new chance to load
  fallback: ReactNode;
  children: ReactNode;
}

interface State {
  failed: boolean;
  key: string;
}

let warned = false;

/** Shows `fallback` (the built-in model, or nothing for scenery) when a model fails to load, so the game stays playable. A new `resetKey`
 *  forgets the failure without remounting, so a deferred render still keeps the old set on the board meanwhile. */
export class ModelBoundary extends Component<Props, State> {
  state: State = { failed: false, key: this.props.resetKey };

  static getDerivedStateFromProps({ resetKey }: Props, state: State): State | null {
    return resetKey === state.key ? null : { failed: false, key: resetKey };
  }

  static getDerivedStateFromError(): Pick<State, 'failed'> {
    return { failed: true };
  }

  componentDidCatch(error: unknown) {
    if (!warned) console.warn('A model failed to load; showing its fallback instead.', error);
    warned = true;
  }

  render() {
    return this.state.failed ? this.props.fallback : this.props.children;
  }
}
