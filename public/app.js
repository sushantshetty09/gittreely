const OWNER = "sushantshetty09";   // the tree on show until a visitor asks for their own
const PICTURES = "https://avatars.githubusercontent.com/";
const $ = (id) => document.getElementById(id);
const calm = matchMedia("(prefers-reduced-motion:reduce)").matches;
let latest = 0;

/** Swaps in a person's tree once it has loaded. Resolves with the numbers it was drawn from. */
const grow = (name) => new Promise((resolve, reject) => {
  $("pic").querySelector(".next")?.remove();
  const tree = document.createElement("github-tree");
  tree.className = "next";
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
  tree.setAttribute("src", `/${name}`);
  $("pic").append(tree);
});

/** Public profile, straight from GitHub to the visitor's browser. Null if GitHub is busy. */
const profile = async (name) => {
  try {
    const res = await fetch(`https://api.github.com/users/${encodeURIComponent(name)}`);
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

const showLine = (name) => {
  $("code").textContent = `[![My contribution tree](${location.origin}/${name})](${location.origin})`;
  $("edit").href = `https://github.com/${name}/${name}/edit/main/README.md`;
  $("say").textContent = "";
};

grow(OWNER).catch(() => {});

$("f").addEventListener("submit", async (e) => {
  e.preventDefault();
  const name = $("u").value.trim(), turn = ++latest;
  $("state").textContent = "Growing your tree…";
  $("out").hidden = true;
  try {
    const [data, person] = await Promise.all([grow(name), profile(name)]);
    if (turn !== latest) return;
    showPerson(name, person);
    showLanguages(data);
    showLine(person?.login ?? name);
    $("out").hidden = false;
    $("state").textContent = "";
    $("pic").scrollIntoView({ block: "nearest", behavior: calm ? "auto" : "smooth" });
  } catch (problem) {
    if (turn === latest) $("state").textContent = problem.message;
  }
});

$("copy").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText($("code").textContent);
    $("say").textContent = "Copied. Now open your README and paste it.";
  } catch {
    getSelection().selectAllChildren($("code"));
    $("say").textContent = "The line is selected. Copy it from the menu.";
  }
});
