/* <github-tree src="tree.svg"></github-tree>
   Puts the tree inside a web page, where scrolling and the cursor become wind.
   The sun, moon and shadows follow the visitor's clock. Add hour="21" to fix the time.
   Leaves fall only when the phone, or the browser window on a computer, is shaken. */
const JOLT = 14, WINDOW_JOLT = 40;            // m/s² between two readings, pixels between two looks
const JOLTS = 3, JOLT_GAP = 80, SHAKE_TIME = 1000, JOLT_PUSH = 6;   // a shake is 3 separate jolts within a second
const SUNRISE = 6, SUNSET = 18, LOW = 1.25;  // hours; the sun is low for this long after rising and before setting

/** Where the sun or moon stands at an hour from 0 to 24, and the shadow it casts. */
const skyAt = (hour) => {
  const isDay = hour >= SUNRISE && hour < SUNSET;
  const part = isDay ? (hour - SUNRISE) / (SUNSET - SUNRISE) : ((hour - SUNSET + 24) % 24) / (24 - SUNSET + SUNRISE);
  const climb = Math.sin(Math.PI * part) ** 0.6;
  const x = part < 0.5 ? 70 + 260 * part : 830 - 260 * (1 - part);     // up on the left, down on the right, clear of the tree
  const y = 415 - 325 * climb;
  const isLow = isDay && Math.min(hour - SUNRISE, SUNSET - hour) < LOW;
  return {
    time: isLow ? "low-sun" : isDay ? "day" : "night", x, y,
    lean: Math.max(-1.5, Math.min(1.5, 0.7 * (450 - x) / (470 - y))),  // a low light throws a long shadow
    strength: 0.45 + 0.55 * climb,
  };
};

class GitHubTree extends HTMLElement {
  static observedAttributes = ["hour"];
  attributeChangedCallback() { this.setSky(); }
  /** Follows the visitor's clock, or the "hour" attribute (0 to 24) if there is one. */
  setSky() {
    if (!this.svg) return;
    const now = new Date(), set = parseFloat(this.getAttribute("hour"));
    const sky = skyAt(Number.isFinite(set) ? ((set % 24) + 24) % 24 : now.getHours() + now.getMinutes() / 60);
    this.svg.classList.remove("day", "low-sun", "night");
    this.svg.classList.add(sky.time);
    const values = { "--lx": `${sky.x.toFixed(1)}px`, "--ly": `${sky.y.toFixed(1)}px`, "--lean": sky.lean.toFixed(3), "--high": sky.strength.toFixed(2) };
    for (const [name, value] of Object.entries(values)) this.svg.style.setProperty(name, value);
    this.dataset.time = sky.time;
    this.dispatchEvent(new Event("sky"));
  }
  async connectedCallback() {
    if (this.svg) return;
    if (this.getAttribute("src") && !this.shadowRoot) {
      const res = await fetch(this.getAttribute("src")).catch(() => null);
      if (!res?.ok) return void this.dispatchEvent(new Event("error"));
      const doc = new DOMParser().parseFromString(await res.text(), "image/svg+xml");
      this.replaceChildren(document.importNode(doc.documentElement, true));
      if (!this.isConnected) return;
    }
    this.svg = this.querySelector("svg") || this.shadowRoot?.querySelector("svg");
    if (!this.svg) return;
    const root = this.shadowRoot || this.attachShadow({ mode: "open" });   // keeps the tree's styles off your page
    root.replaceChildren(this.svg);
    this.style.display = "block";
    this.svg.style.cssText = "width:100%;height:auto;display:block";
    this.stop = new AbortController();
    this.svg.classList.add("live");            // turns off the shakes a README picture makes by itself
    this.setSky();
    const clock = setInterval(() => this.setSky(), 60000);
    this.stop.signal.addEventListener("abort", () => clearInterval(clock));
    this.dispatchEvent(new Event("load"));
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    // Damped springs: the trunk is heavy and slow, branches follow, twigs whip about and settle last.
    let push = 0, lastY = scrollY, lastX = null, frame = 0;
    let springs = [["--wind", 0.03, 0.92], ["--wind-b", 0.05, 0.92], ["--wind-w", 0.1, 0.93]]
      .map(([name, pull, keep]) => ({ name, pull, keep, bend: 0, speed: 0 }));
    const tick = () => {
      if (!this.svg) return;                   // the tree was taken off the page
      push *= 0.9;
      springs = springs.map((s) => {
        const speed = (s.speed + (push - s.bend) * s.pull) * s.keep;
        return { ...s, speed, bend: s.bend + speed };
      });
      const still = springs.every((s) => Math.abs(s.bend) + Math.abs(s.speed) + Math.abs(push) < 0.004);
      if (still) {
        push = 0;
        springs = springs.map((s) => ({ ...s, bend: 0, speed: 0 }));
      }
      for (const s of springs) this.svg.style.setProperty(s.name, s.bend.toFixed(3));
      frame = still ? 0 : requestAnimationFrame(tick);
    };
    const gust = (force) => {
      push = Math.max(-7, Math.min(7, push + force));
      frame ||= requestAnimationFrame(tick);
    };
    const on = { passive: true, signal: this.stop.signal };
    addEventListener("scroll", () => { gust((scrollY - lastY) * 0.035); lastY = scrollY; }, on);
    this.addEventListener("pointermove", (e) => { if (lastX !== null) gust((e.clientX - lastX) * 0.05); lastX = e.clientX; }, on);
    this.addEventListener("pointerleave", () => { lastX = null; }, on);
    this.feelShakes(on, gust, () => this.dropLeaves());
  }
  feelShakes(on, gust, shaken) {
    let jolts = [], last = null, wasX = screenX, wasY = screenY, wayX = 0, wayY = 0;
    const jolt = (side) => {
      const now = performance.now();
      if (now - jolts.at(-1) < JOLT_GAP) return;
      gust(side < 0 ? -JOLT_PUSH : JOLT_PUSH);  // every jolt swings the whole tree
      jolts = [...jolts.filter((t) => now - t < SHAKE_TIME), now];
      if (jolts.length < JOLTS) return;
      jolts = [];
      shaken();
    };
    addEventListener("devicemotion", ({ accelerationIncludingGravity: a }) => {
      if (!a || a.x === null) return;
      if (last && Math.hypot(a.x - last.x, a.y - last.y, a.z - last.z) > JOLT) jolt(a.x - last.x);
      last = { x: a.x, y: a.y, z: a.z };
    }, on);
    const timer = setInterval(() => {          // browsers send no event when their window moves
      const dx = screenX - wasX, dy = screenY - wasY;
      wasX = screenX; wasY = screenY;
      if (Math.hypot(dx, dy) < WINDOW_JOLT) return;
      if (dx * wayX + dy * wayY < 0) jolt(dx); // only a change of direction counts, not a plain drag
      wayX = dx; wayY = dy;
    }, 100);
    on.signal.addEventListener("abort", () => clearInterval(timer));
    // iPhones share motion only after the visitor taps and agrees.
    if (typeof globalThis.DeviceMotionEvent?.requestPermission === "function")
      this.addEventListener("click", () => { DeviceMotionEvent.requestPermission().catch(() => {}); }, { ...on, once: true });
  }
  dropLeaves() {
    if (this.svg.getAnimations({ subtree: true }).some((a) => a.animationName === "fall")) return;   // still falling
    this.svg.classList.remove("shaken");
    this.svg.getBoundingClientRect();          // lets the same animation start again
    this.svg.classList.add("shaken");
  }
  disconnectedCallback() { this.stop?.abort(); this.svg = null; }
}
customElements.define("github-tree", GitHubTree);
