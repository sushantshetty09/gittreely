const FIRST = "torvalds";   // the tree on show until a visitor asks for another
/* GitHub Pages can't draw trees, so the copy of this page there asks the server on Vercel. */
const SERVER = location.hostname.endsWith(".github.io") ? "https://github-contribution-tree.vercel.app" : location.origin;
const BASE = new URL(".", document.currentScript.src).pathname;   // "/", or "/gittreely/" on GitHub Pages
const PATIENCE = 4000;   // ms to wait for GitHub before showing the page without its answer
const PICTURES = "https://avatars.githubusercontent.com/";
const $ = (id) => document.getElementById(id);
const calm = matchMedia("(prefers-reduced-motion:reduce)").matches;
const DAY_HOUR = 10, NIGHT_HOUR = 21.5;   // what the sky switch sets
let latest = 0, chosenHour = null;        // null follows the visitor's clock

/** Matches the page to the tree's sky: the visitor's clock, or the sky switch once it is used. */
function showTime() {
  const clock = new Date();
  const { time } = skyAt(chosenHour ?? clock.getHours() + clock.getMinutes() / 60);
  document.documentElement.dataset.time = time;
  $("sky").setAttribute("aria-checked", time === "night");
}

/** Swaps in a person's tree once it has loaded. Resolves with the numbers it was drawn from. */
const grow = (name) => new Promise((resolve, reject) => {
  $("pic").querySelector(".next")?.remove();
  const tree = document.createElement("github-tree");
  tree.className = "next";
  if (chosenHour !== null) tree.setAttribute("hour", chosenHour);
  tree.addEventListener("sky", showTime);
  tree.addEventListener("error", () => { tree.remove(); reject(new Error("The tree didn’t load. Check your connection and try again.")); });
  tree.addEventListener("load", () => {
    const card = tree.svg.querySelector("clipPath rect");
    if (!card) {                                     // the server draws problems as a picture of words
      const words = tree.svg.textContent.trim();
      tree.remove();
      return reject(new Error(words));
    }
    card.setAttribute("rx", 0);                      // square corners blend into the page
    for (const old of [...$("pic").children]) if (old !== tree) old.remove();
    tree.className = "";
    resolve(JSON.parse(tree.svg.querySelector("metadata")?.textContent || "null"));
  });
  tree.setAttribute("src", `${SERVER}/api/svg?username=${encodeURIComponent(name)}`);   // /name opens this page in a browser
  $("pic").append(tree);
});

/** Public profile, straight from GitHub to the visitor's browser. Null if GitHub is busy. */
const profile = async (name) => {
  try {
    const res = await fetch(`https://api.github.com/users/${encodeURIComponent(name)}`, { signal: AbortSignal.timeout(PATIENCE) });
    return res.ok ? await res.json() : null;
  } catch {
    return null;
  }
};

const element = (tag, text) => Object.assign(document.createElement(tag), { textContent: text });

const showPerson = (name, person) => {
  const login = person?.login ?? name;
  $("face").hidden = !person?.avatar_url?.startsWith(PICTURES);
  if (!$("face").hidden) $("face").src = person.avatar_url;
  $("name").textContent = person?.name || login;
  $("login").textContent = `@${login} on GitHub`;
  $("login").href = `https://github.com/${login}`;
  $("bio").textContent = person?.bio?.trim() ?? "";
  $("facts").replaceChildren(...(person ? [
    ["Public repos", person.public_repos.toLocaleString()],
    ["Followers", person.followers.toLocaleString()],
    ["Joined GitHub", new Date(person.created_at).toLocaleDateString(undefined, { year: "numeric", month: "short" })],
  ] : []).map(([label, value]) => {
    const fact = document.createElement("div");
    fact.append(element("dt", label), element("dd", value));
    return fact;
  }));
  $("busy").hidden = Boolean(person);
};

/** Names the language with the most commits, and its share of them all. */
const showFavourite = (data) => {
  const langs = data?.languages ?? [], total = langs.reduce((sum, l) => sum + l.commits, 0);
  $("top").hidden = !langs.length;
  if (!langs.length) return;
  const best = langs.reduce((a, b) => (b.commits > a.commits ? b : a));
  $("top").style.borderColor = best.color;
  $("best").textContent = best.name;
  $("share").textContent = `${Math.round(100 * best.commits / total)}% of commits`;
};

const showLanguages = (data) => {
  const langs = [...(data?.languages ?? [])].sort((a, b) => b.commits - a.commits);
  const most = langs[0]?.commits ?? 1;
  $("langs").replaceChildren(...langs.map(({ name, commits, color }) => {
    const row = document.createElement("li"), bar = document.createElement("i");
    bar.style.background = color;
    bar.style.width = `${Math.max(1.5, 100 * commits / most)}%`;
    row.append(element("span", name), element("b", commits.toLocaleString()), bar);
    return row;
  }));
  $("counted").textContent = langs.length ? "Commits in each language, from public repos. A repo’s commits are shared between its languages."
    : data ? "No public commits yet. Leaves will appear after the first one." : "";
};

/** Names every leafy branch on the tree being shown, with the leaf colour it really has there. */
const showNames = (data) => {
  const langs = [...(data?.languages ?? [])].sort((a, b) => b.commits - a.commits);
  $("named").hidden = !langs.length;
  $("whose").textContent = `Branches on @${data?.login}’s tree`;
  $("names").replaceChildren(...langs.map(({ name, commits, color, leaf, resting }) => {
    const item = document.createElement("li"), icon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    const shape = document.createElementNS(icon.namespaceURI, "use");
    icon.setAttribute("viewBox", "-8 -20 16 25");
    icon.setAttribute("aria-hidden", "true");
    icon.setAttribute("fill", leaf ?? color);
    shape.setAttribute("href", "#leaf");
    icon.append(shape);
    const count = `${commits.toLocaleString()} ${commits === 1 ? "commit" : "commits"}`;
    item.append(icon, element("b", name), element("span", resting ? `${count}, none for a year` : count));
    return item;
  }));
};

/** The line carries its owner's time zone, because a picture on GitHub can't read a clock. */
const lineFor = (name) => `### My Gittreely tree\n\n[![My Gittreely tree](${SERVER}/${name}?utc=${-new Date().getTimezoneOffset() / 60})](${location.origin}${BASE.slice(0, -1)})`;

const api = async (path) => {
  const res = await fetch(`https://api.github.com/${path}`, { signal: AbortSignal.timeout(PATIENCE) });
  if (!res.ok && res.status !== 404) throw new Error("GitHub is busy");
  return res.ok ? res.json() : null;
};

/** Finds the shortest way to get the line into a person's profile README. */
const planFor = async (name) => {
  const repo = `${name}/${name}`, fallback = { kind: "edit", href: `https://github.com/${repo}` };
  try {
    const readme = await api(`repos/${repo}/readme`);
    if (readme) {
      const text = atob(readme.content.replace(/\s/g, "")).toLowerCase(), address = `${SERVER}/${name}`.toLowerCase();
      const kind = text.includes(`${address}?utc=`) ? "done" : text.includes(address) ? "update" : "edit";
      return { kind, href: kind === "done" ? readme.html_url : readme.html_url.replace("/blob/", "/edit/") };
    }
    const found = await api(`repos/${repo}`);
    if (found) {
      const file = new URLSearchParams({ filename: "README.md", value: `${lineFor(name)}\n` });
      return { kind: "fill", href: `https://github.com/${repo}/new/${found.default_branch}?${file}` };
    }
    return { kind: "create", href: `https://github.com/new?${new URLSearchParams({ name, visibility: "public" })}` };
  } catch {
    return fallback;
  }
};

const PLANS = {
  edit: ["Add to my README", "We’ll copy the line and open your README on GitHub. Paste it where you like, then press Commit changes."],
  update: ["Update my README", "Your README has an older tree line without the time of day. We’ll copy the new line and open your README on GitHub. Replace the old line with it, then press Commit changes."],
  fill: ["Add to my README", "We’ll open a new README on GitHub with the line already in it. Just press Commit changes."],
  create: ["Create my profile README", "You don’t have a profile README yet. We’ll open GitHub with the right name filled in. Tick “Add README”, press Create, then come back here."],
  done: ["See it in my README", "Your README already has this tree. It updates by itself."],
};

const showLine = (name, plan) => {
  const [label, how] = PLANS[plan.kind];
  $("code").textContent = lineFor(name);
  $("add").textContent = label;
  $("add").href = plan.href;
  $("add").dataset.kind = plan.kind;
  $("how").textContent = how;
  $("added").textContent = $("say").textContent = "";
};

showTime();
$("sky").addEventListener("click", () => {
  chosenHour = $("sky").getAttribute("aria-checked") === "true" ? DAY_HOUR : NIGHT_HOUR;
  for (const tree of $("pic").querySelectorAll("github-tree")) tree.setAttribute("hour", chosenHour);
  showTime();
});

/** The project's real star count. The link just says "Star" if GitHub is busy. */
api("repos/sushantshetty09/gittreely").then((repo) => {
  if (!repo) return;
  const stars = repo.stargazers_count;
  $("count").textContent = new Intl.NumberFormat("en", { notation: "compact", maximumFractionDigits: 1 }).format(stars);
  $("stars").setAttribute("aria-label", `Star this project on GitHub. Stars so far: ${stars}`);
}).catch(() => {});

const markExample = (name) => {
  for (const button of document.querySelectorAll(".examples button")) button.setAttribute("aria-pressed", button.dataset.name === name);
};
/** The person in the address, as in /octocat. Null on the front page. */
const nameInAddress = () => location.pathname.slice(BASE.length).match(/^[A-Za-z0-9-]+$/)?.[0] ?? null;

if (!nameInAddress()) markExample(FIRST);
if (!nameInAddress()) Promise.all([grow(FIRST), profile(FIRST)]).then(([data, person]) => {
  if (latest) return;
  describe(FIRST, person, data);
  $("plant").hidden = true;
  $("out").hidden = false;
}).catch(() => {});

const describe = (name, person, data) => {
  showPerson(name, person);
  showFavourite(data);
  showLanguages(data);
  showNames(data);
};

/** Shows a tree and the person behind it. Only a visitor's own tree comes with the README line. */
const show = async (name, isOwn) => {
  const turn = ++latest;
  $("u").value = isOwn ? name : "";       // the box never keeps a name that isn't on show
  $("state").textContent = isOwn ? "Growing your tree…" : "Growing the tree…";
  $("out").hidden = true;
  try {
    const [data, person, plan] = await Promise.all([grow(name), profile(name), isOwn ? planFor(name) : null]);
    if (turn !== latest) return;
    describe(name, person, data);
    if (plan) showLine(person?.login ?? name, plan);
    markExample(isOwn ? null : name);
    $("plant").hidden = !isOwn;
    $("out").hidden = false;
    $("state").textContent = "";
    $("pic").scrollIntoView({ block: "nearest", behavior: calm ? "auto" : "smooth" });
  } catch (problem) {
    if (turn === latest) $("state").textContent = problem.message;
  }
};
$("f").addEventListener("submit", (e) => {
  e.preventDefault();
  open($("u").value.trim(), true);
});
const examples = [...document.querySelectorAll(".examples button")];
for (const button of examples) button.addEventListener("click", () => open(button.dataset.name, false));

/** Shows a tree and puts its name in the address, so the page can be shared and reloaded. */
function open(name, isOwn) {
  if (nameInAddress() !== name) history.pushState(null, "", BASE + name);
  show(name, isOwn);
}

const showAddress = () => {
  const name = nameInAddress(), isOwn = Boolean(name) && !examples.some((button) => button.dataset.name === name);
  show(name ?? FIRST, isOwn);
};
addEventListener("popstate", showAddress);
if (nameInAddress()) showAddress();

const selectLine = () => getSelection().selectAllChildren($("code"));

$("add").addEventListener("click", () => {
  if (!["edit", "update"].includes($("add").dataset.kind)) return;
  selectLine();                                  // copied at once, before GitHub opens and takes the focus
  $("added").textContent = document.execCommand("copy") ? "Line copied. Paste it into your README on GitHub." : "Copy the line below, then paste it into your README on GitHub.";
});

$("copy").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText($("code").textContent);
    $("say").textContent = "Copied. Now open your README and paste it.";
  } catch {
    selectLine();
    $("say").textContent = "The line is selected. Copy it from the menu.";
  }
});
