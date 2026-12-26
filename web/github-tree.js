/* <github-tree src="tree.svg"></github-tree>
   Puts the tree inside a web page, where scrolling and the cursor become wind. */
class GitHubTree extends HTMLElement {
  async connectedCallback() {
    if (this.svg) return;
    if (this.getAttribute("src") && !this.shadowRoot) {
      const res = await fetch(this.getAttribute("src"));
      if (!res.ok) return;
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
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    let bend = 0, speed = 0, push = 0, lastY = scrollY, lastX = null, frame = 0;
    const tick = () => {                       // a damped spring, so branches swing back and settle
      speed = (speed + (push - bend) * 0.045) * 0.9;
      bend += speed;
      push *= 0.9;
      const still = Math.abs(bend) + Math.abs(speed) + Math.abs(push) < 0.004;
      if (still) bend = speed = push = 0;
      this.svg.style.setProperty("--wind", bend.toFixed(3));
      frame = still ? 0 : requestAnimationFrame(tick);
    };
    const gust = (force) => {
      push = Math.max(-7, Math.min(7, push + force));
      frame ||= requestAnimationFrame(tick);
    };
    this.stop = new AbortController();
    const on = { passive: true, signal: this.stop.signal };
    addEventListener("scroll", () => { gust((scrollY - lastY) * 0.035); lastY = scrollY; }, on);
    this.addEventListener("pointermove", (e) => { if (lastX !== null) gust((e.clientX - lastX) * 0.05); lastX = e.clientX; }, on);
    this.addEventListener("pointerleave", () => { lastX = null; }, on);
  }
  disconnectedCallback() { this.stop?.abort(); this.svg = null; }
}
customElements.define("github-tree", GitHubTree);
