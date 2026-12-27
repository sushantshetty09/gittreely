/* Helps a visitor put their tree in their profile README. Everything runs in their own GitHub repository. */
const $ = (id) => document.getElementById(id);
const WORKFLOW = ".github/workflows/tree.yml";
const OLD_ADDRESS = "contribution-tree.vercel.app/";   // README lines from before the GitHub Action

const pictureOf = (name) => `https://raw.githubusercontent.com/${name}/${name}/gittreely-output/tree.svg`;
const lineFor = (name) => `### My Gittreely tree\n\n[![My Gittreely tree](${pictureOf(name)})](https://sushantshetty09.github.io/gittreely/${name})`;

/** Draws the tree every hour. It carries its owner's time zone, because a picture on GitHub can't read a clock. */
const workflow = () => `name: tree
on:
  push: { paths: [${WORKFLOW}] }
  schedule: [{ cron: "7 * * * *" }]
  workflow_dispatch:
permissions:
  contents: write
jobs:
  tree:
    runs-on: ubuntu-latest
    steps:
      - uses: sushantshetty09/gittreely@v1
        with:
          outputs: tree.svg?utc=${-new Date().getTimezoneOffset() / 60}
`;

const askGitHub = async (path) => {
  const res = await fetch(`https://api.github.com/${path}`, { signal: AbortSignal.timeout(PATIENCE) });
  if (!res.ok && res.status !== 404) throw new Error("GitHub is busy");
  return res.ok ? res.json() : null;
};

const isGrowing = (name) => fetch(pictureOf(name), { method: "HEAD", signal: AbortSignal.timeout(PATIENCE) }).then((res) => res.ok, () => false);

const newFile = (repo, branch, filename, value) => `https://github.com/${repo}/new/${branch}?filename=${encodeURIComponent(filename)}&value=${encodeURIComponent(value)}`;

/** What is left to do, as { start, readme }, each with a kind from STEPS and a link. */
const planFor = async (name) => {
  const repo = `${name}/${name}`, home = `https://github.com/${repo}`;
  try {
    const [found, readme, growing] = await Promise.all([askGitHub(`repos/${repo}`), askGitHub(`repos/${repo}/readme`), isGrowing(name)]);
    if (!found) return { start: { kind: "create", href: `https://github.com/new?${new URLSearchParams({ name, visibility: "public" })}` }, readme: { kind: "paste", href: home } };
    const branch = found.default_branch;
    const start = growing ? { kind: "growing", href: `${home}/actions` } : { kind: "start", href: newFile(repo, branch, WORKFLOW, workflow()) };
    if (!readme) return { start, readme: { kind: "fill", href: newFile(repo, branch, "README.md", `${lineFor(name)}\n`) } };
    const text = atob(readme.content.replace(/\s/g, "")).toLowerCase();
    const kind = text.includes(pictureOf(name).toLowerCase()) ? "done" : text.includes(OLD_ADDRESS) ? "replace" : "paste";
    return { start, readme: { kind, href: kind === "done" ? readme.html_url : readme.html_url.replace("/blob/", "/edit/") } };
  } catch {
    return { start: { kind: "start", href: newFile(repo, "main", WORKFLOW, workflow()) }, readme: { kind: "paste", href: home } };
  }
};

const STEPS = {
  create: ["Create my profile repository", "You don’t have a profile repository yet. We’ll open GitHub with the right name filled in. Tick “Add README”, press Create, then come back and reload this page."],
  start: ["Start my tree", "We’ll open a small file on GitHub, already filled in. Press Commit changes. GitHub then draws your tree in about a minute, and again every hour."],
  growing: ["See it on GitHub", "Done. GitHub is already drawing your tree."],
  paste: ["Copy and open my README", "Paste these lines where you like, then press Commit changes."],
  replace: ["Copy and open my README", "Your README has an older tree line. Replace it with these lines, then press Commit changes."],
  fill: ["Open a new README", "We’ll open a new README on GitHub with these lines already in it. Press Commit changes."],
  done: ["See it in my README", "Done. Your README already has this tree."],
};

const showStep = (button, words, { kind, href }) => {
  const [label, how] = STEPS[kind];
  Object.assign(button, { textContent: label, href });
  button.dataset.kind = kind;
  words.textContent = how;
};

const showPlan = (name, plan) => {
  $("code").textContent = lineFor(name);
  showStep($("start"), $("start-how"), plan.start);
  showStep($("add"), $("how"), plan.readme);
  $("say").textContent = "";
};

const selectLine = () => getSelection().selectAllChildren($("code"));

$("add").addEventListener("click", () => {
  if (!["paste", "replace"].includes($("add").dataset.kind)) return;
  selectLine();                                  // copied at once, before GitHub opens and takes the focus
  $("say").textContent = document.execCommand("copy") ? "Copied. Paste the lines into your README on GitHub." : "Copy the lines above, then paste them into your README on GitHub.";
});

$("copy").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText($("code").textContent);
    $("say").textContent = "Copied. Now open your README and paste the lines.";
  } catch {
    selectLine();
    $("say").textContent = "The lines are selected. Copy them from the menu.";
  }
});
