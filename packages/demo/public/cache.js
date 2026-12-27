/* Keeps answers in the browser, so a tree seen before opens at once, even when a server is slow or down. */
const SHELF = "gittreely-1", MOST_KEPT = 40;
const FRESH = 15 * 60e3, USABLE = 24 * 3600e3;   // ms an answer is used as it is, and used while a new one is fetched
const PATIENCE = 4000;   // ms to wait for GitHub before showing the page without its answer

const keep = async (shelf, url, text) => {
  await shelf.put(url, new Response(text, { headers: { "x-saved": Date.now() } }));
  const kept = await shelf.keys();               // oldest first
  await Promise.all(kept.slice(0, -MOST_KEPT).map((old) => shelf.delete(old)));
};

/** The text at an address, from the browser when possible. Only answers that pass isGood are kept. */
const remembered = async (url, patience, isGood = () => true) => {
  const shelf = await globalThis.caches?.open(SHELF).catch(() => null);   // private windows may refuse
  const saved = await shelf?.match(url).catch(() => null);
  const age = saved ? Date.now() - saved.headers.get("x-saved") : Infinity;
  const ask = async () => {
    const res = await fetch(url, { signal: AbortSignal.timeout(patience) });
    if (!res.ok) throw new Error(`${res.status}`);
    const text = await res.text();
    if (!isGood(text)) return saved ? saved.text() : text;
    if (shelf) keep(shelf, url, text).catch(() => {});                    // a full disk only means no saved copy
    return text;
  };
  if (age < FRESH) return saved.text();
  if (age < USABLE) {
    ask().catch(() => {});                       // the new copy is for the next visit
    return saved.text();
  }
  return ask().catch((problem) => {
    if (saved) return saved.text();
    throw problem;
  });
};
