/** Frames per second below which quality steps down. A little under 60, so small dips do not count. */
const ENOUGH = 50;
/** Below this the map is hard to use, so quality drops even if it helps only a little. */
const POOR = 28;

/** Picks a quality step (0 = best) from measured frame rates. */
export class Governor {
  step = 0;
  private low = 0;
  private first = 0;
  private settled = false;
  private readonly last: number;

  constructor(last: number) {
    this.last = last;
  }

  sample(fps: number) {
    if (this.settled) return this.step;
    this.low = fps < ENOUGH ? this.low + 1 : 0;
    if (this.low < 2) return this.step; // one slow second is often just loading
    this.low = 0;
    if (this.step === 0) this.first = fps;
    // Two steps without any gain: the device itself caps the rate (iPad Low Power Mode stops at 30), so give the sharpness back.
    if (this.step === 2 && fps >= POOR && fps < this.first * 1.1) {
      this.settled = true;
      return this.step = 0;
    }
    return this.step = Math.min(this.step + 1, this.last);
  }
}
