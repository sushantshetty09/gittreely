<h1 align="center">GitHub Contribution Tree</h1>

<p align="center">Your commits, grown into a living tree.</p>

<p align="center"><img src="https://raw.githubusercontent.com/sushantshetty09/GitHub-Contribution-Tree/contribution-tree/tree.svg" width="100%" alt="Sushant Shetty's contribution tree, with one branch per programming language"></p>

## How to read it

| On the tree | What it means |
|---|---|
| **A branch** | A programming language. Every tree has 8 to 10: yours, plus the most common ones. |
| **Leaves** | Your commits in that language. More commits, more leaves. |
| **Darker leaves** | You've committed a lot in that language. |
| **Brown leaves** | You haven't touched it for a year. |
| **A bare branch** | You haven't used that language yet. |
| **A thick trunk** | You've been on GitHub for many years. |

The wind, the falling leaves and the shadow are always moving. The tree follows light and dark mode, and its shape comes from your username, so nobody else has yours.

The common languages are JavaScript, Python, TypeScript, Java, C++, C#, Go and PHP. No commits yet? Every branch is bare, waiting for the first one.

## Add yours

**1.** In your profile repo (`your-name/your-name`), create `.github/workflows/tree.yml`:

```yaml
name: Contribution tree
on:
  schedule: [{ cron: "23 3 * * *" }]
  workflow_dispatch:
permissions:
  contents: write
jobs:
  tree:
    runs-on: ubuntu-latest
    steps:
      - uses: sushantshetty09/GitHub-Contribution-Tree@main
```

**2.** Open the **Actions** tab, choose **Contribution tree** and press **Run workflow**.

**3.** Add this to your `README.md`, with your username in both places:

```html
<img src="https://raw.githubusercontent.com/YOUR-NAME/YOUR-NAME/contribution-tree/tree.svg" width="100%" alt="My contribution tree">
```

It redraws itself every day. The drawing lives on its own `contribution-tree` branch, so your main history stays clean.

### Action inputs

| Input | Default | Description |
|---|---|---|
| `username` | `${{ github.repository_owner }}` | GitHub username whose tree to draw |
| `token` | `${{ github.token }}` | Token used to read public contributions and push the drawing |
| `branch` | `contribution-tree` | Target branch for the generated SVG (overwritten on every run) |

## On your own website

GitHub shows README pictures as plain images, so there the wind blows by itself. On a normal web page the tree also **bends when people scroll or move the cursor over it**:

```html
<script src="github-tree.js"></script>
<github-tree src="tree.svg"></github-tree>
```

Copy [`web/github-tree.js`](web/github-tree.js) and your `tree.svg` into your site.

## Good to know

- **Public repos only.** Private repos are never drawn, and forks are left out.
- A repo's commits are shared between its languages by how much code each one has (languages under 5% of a repo and setup files like `Dockerfile`/`Makefile` are ignored).
- If you use more than ten languages, the ten with the most commits get a branch.
- Built with Python's standard library only (Python 3.11+ required).

## Run it locally

Requires Python 3.11 or newer. No extra packages needed.

```bash
GITHUB_TOKEN=your_token python3 -m tree your-name -o tree.svg
GITHUB_TOKEN=your_token python3 -m tree your-name --save summary.json -o tree.svg
python3 -m tree --data tests/fixtures/veteran.json -o tree.svg   # sample data, no token
python3 -m unittest
```

| Flag | Description |
|---|---|
| `-o`, `--output` | Output SVG path (defaults to `tree.svg`) |
| `--data` | Draw from a saved JSON summary instead of calling the GitHub API |
| `--save` | Save the fetched JSON summary to a file |

## Project structure

| Path | Description |
|---|---|
| `tree/fetch.py` | Fetches public commit history per language via GitHub GraphQL API |
| `tree/model.py` | Computes deterministic tree geometry (trunk, branches, twigs, leaves) |
| `tree/render.py` | Renders the self-contained, script-free animated SVG (light/dark mode) |
| `tree/__main__.py` | Command-line interface (`python3 -m tree`) |
| `web/github-tree.js` | `<github-tree>` web component adding scroll/cursor wind physics |
| `action.yml` / `publish.sh` | Composite GitHub Action that generates and publishes `tree.svg` |
| `tests/` | Unit tests and sample JSON fixtures |

## Contributing

Ideas, bug reports and pull requests are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md).

## License

All Rights Reserved — © 2026 Sushant Shetty. See [LICENSE](LICENSE) for full terms.

You may run this GitHub Action for your own profile and open pull requests to help improve this repository, but copying, modifying, redistributing, or republishing the codebase as your own project is not permitted without written permission.
