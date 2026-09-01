export interface ReplayTransition {
  state: number[];
  actionIndex: number;
  reward: number;
  nextState: number[];
  done: boolean;
  stateKey: string;
}

export class ReplayBuffer {
  private data: ReplayTransition[] = [];
  private maxSize: number;

  constructor(maxSize: number) {
    this.maxSize = Math.max(128, maxSize);
  }

  push(t: ReplayTransition): void {
    if (this.data.length >= this.maxSize) {
      this.data.shift();
    }
    this.data.push(t);
  }

  sample(batchSize: number): ReplayTransition[] {
    const out: ReplayTransition[] = [];
    const n = Math.min(batchSize, this.data.length);
    for (let i = 0; i < n; i++) {
      const idx = Math.floor(Math.random() * this.data.length);
      out.push(this.data[idx]);
    }
    return out;
  }

  get size(): number {
    return this.data.length;
  }
}

