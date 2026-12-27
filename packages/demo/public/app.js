const FIRST = "torvalds";   // the tree on show until a visitor asks for another
/* GitHub Pages can't draw trees, so this server draws the ones that weren't drawn ahead of time. */
const SERVER = "https://github-contribution-tree.vercel.app";
const BASE = new URL(".", document.currentScript.src).pathname;   // "/gittreely/" on GitHub Pages
const TREE_PATIENCE = 30000;   // ms to wait for a tree that is drawn for the first time
const SLOW = 2500;         // ms before the page explains the wait
const PICTURES = "https://avatars.githubusercontent.com/";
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

const examples = [...document.querySelectorAll(".examples button")];
const isExample = (name) => examples.some((button) => button.dataset.name === name);

/** A file drawn when the site was built. Null if there is none. */
const ready = async (file) => {
  try {
    const res = await fetch(`${BASE}trees/${file}`);
    return res.ok ? await res.text() : null;
  } catch {
    return null;
  }
};

const treeOf = async (name) => {
  const drawn = isExample(name) ? await ready(`${name}.svg`) : null;
  if (drawn) return drawn;
  try {
    return await remembered(`${SERVER}/api/svg?username=${encodeURIComponent(name)}`, TREE_PATIENCE, (text) => text.includes("<metadata>"));
  } catch {
    throw new Error("The tree didn’t load. Check your connection and try again.");
  }
};

/** Puts a drawing on the page and returns the numbers it was drawn from. */
const grow = (text) => {
  const svg = new DOMParser().parseFromString(text, "image/svg+xml").documentElement;
  const numbers = svg.querySelector("metadata");
  if (!numbers) throw new Error(svg.textContent.trim());   // the server draws problems as a picture of words
  svg.querySelector("clipPath rect").setAttribute("rx", 0);   // square corners blend into the page
  const tree = document.createElement("github-tree");
  if (chosenHour !== null) tree.setAttribute("hour", chosenHour);
  tree.addEventListener("sky", showTime);
  tree.append(document.importNode(svg, true));
  $("pic").replaceChildren(tree);
  return JSON.parse(numbers.textContent);
};

/** Public profile, straight from GitHub to the visitor's browser. Null if GitHub is busy. */
const profile = async (name) => {
  try {
    return JSON.parse((isExample(name) && await ready(`${name}.json`))
      || await remembered(`https://api.github.com/users/${encodeURIComponent(name.toLowerCase())}`, PATIENCE));
  } catch {
    return null;
  }
};

const element = (tag, text) => Object.assign(document.createElement(tag), { textContent: text });

const showPerson = (name, person) => {
  const login = person?.login ?? name;
  $("face").hidden = !person?.avatar_url?.startsWith(PICTURES);
  if (!$("face").hidden) $("face").src = `${person.avatar_url}&s=224`;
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

showTime();
$("sky").addEventListener("click", () => {
  chosenHour = $("sky").getAttribute("aria-checked") === "true" ? DAY_HOUR : NIGHT_HOUR;
  for (const tree of $("pic").querySelectorAll("github-tree")) tree.setAttribute("hour", chosenHour);
  showTime();
});

/** The project's real star count. The link just says "Star" if GitHub is busy. */
remembered("https://api.github.com/repos/sushantshetty09/gittreely", PATIENCE).then((text) => {
  const stars = JSON.parse(text).stargazers_count;
  $("count").textContent = new Intl.NumberFormat("en", { notation: "compact", maximumFractionDigits: 1 }).format(stars);
  $("stars").setAttribute("aria-label", `Star this project on GitHub. Stars so far: ${stars}`);
}).catch(() => {});

const markExample = (name) => {
  for (const button of examples) button.setAttribute("aria-pressed", button.dataset.name === name);
};
/** The person in the address, as in /octocat. Null on the front page. */
const nameInAddress = () => location.pathname.slice(BASE.length).match(/^[A-Za-z0-9-]+$/)?.[0] ?? null;

/** Shows a tree, then fills in the person behind it. Only a visitor's own tree comes with the README steps. */
const show = async (name, isOwn, isFirst = false) => {
  const turn = ++latest, isStale = () => turn !== latest;
  $("u").value = isOwn ? name : "";       // the box never keeps a name that isn't on show
  $("state").textContent = isFirst ? "" : isOwn ? "Growing your tree…" : "Growing the tree…";
  $("out").hidden = true;
  const slow = setTimeout(() => {
    if (!isStale() && !isFirst) $("state").textContent = "Reading every year of commits. The first time can take about 10 seconds…";
  }, SLOW);
  const asked = profile(name), planned = isOwn ? planFor(name) : null;
  try {
    const text = await treeOf(name);
    if (isStale()) return;
    const data = grow(text);
    showPerson(name, null);
    showFavourite(data);
    showLanguages(data);
    showNames(data);
    markExample(isOwn ? null : name);
    $("busy").hidden = true;
    $("plant").hidden = true;
    $("out").hidden = false;
    $("state").textContent = "";
    if (!isFirst) $("pic").scrollIntoView({ block: "nearest", behavior: calm ? "auto" : "smooth" });
  } catch (problem) {
    if (!isStale() && !isFirst) $("state").textContent = problem.message;
    return;
  } finally {
    clearTimeout(slow);
  }
  const person = await asked;
  if (isStale()) return;
  showPerson(name, person);
  $("busy").hidden = Boolean(person);
  if (!isOwn) return;
  const plan = await planned;
  if (isStale()) return;
  showPlan(person?.login ?? name, plan);
  $("plant").hidden = false;
};

/** Shows a tree and puts its name in the address, so the page can be shared and reloaded. */
const visit = (name, isOwn) => {
  if (nameInAddress() !== name) history.pushState(null, "", BASE + name);
  show(name, isOwn);
};

const showAddress = () => {
  const name = nameInAddress();
  show(name ?? FIRST, Boolean(name) && !isExample(name), !name);
};

$("f").addEventListener("submit", (e) => {
  e.preventDefault();
  visit($("u").value.trim(), true);
});
for (const button of examples) button.addEventListener("click", () => visit(button.dataset.name, false));
addEventListener("popstate", showAddress);
showAddress();
