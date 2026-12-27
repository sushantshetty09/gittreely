<div align="center">

# GitHub Contribution Tree

**Turn your public GitHub commits into an animated tree for your profile.**

[![Stars](https://img.shields.io/github/stars/sushantshetty09/GitHub-Contribution-Tree?style=flat-square&labelColor=1d2b22&color=5f8f50)](https://github.com/sushantshetty09/GitHub-Contribution-Tree/stargazers)
[![Forks](https://img.shields.io/github/forks/sushantshetty09/GitHub-Contribution-Tree?style=flat-square&labelColor=1d2b22&color=5f8f50)](https://github.com/sushantshetty09/GitHub-Contribution-Tree/forks)
[![Issues](https://img.shields.io/github/issues/sushantshetty09/GitHub-Contribution-Tree?style=flat-square&labelColor=1d2b22&color=5f8f50)](https://github.com/sushantshetty09/GitHub-Contribution-Tree/issues)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-5f8f50?style=flat-square&labelColor=1d2b22)

[**See your tree**](https://github-contribution-tree.vercel.app) · [Quick start](#quick-start) · [GitHub Action](#github-action) · [Website component](#website-component) · [Development](#development)

<img src="contribution-tree.gif" width="640" alt="An animated tree with one branch per programming language and leaves for the commits in each.">

<sub>Drawn from sample data. Yours is drawn from your own public commits.</sub>

</div>

## Overview

Each branch is a programming language, and each branch grows leaves as you commit in it. The result is a single animated SVG that works in any GitHub README.

- **One line to install.** Paste an image link into your profile. No account or token needed.
- **Always in sync.** New commits show up by themselves, on every profile that uses a tree.
- **Your own shape.** Your username sets how the tree grows, and your commits fill it in.
- **Day and night.** The sun rises in light mode, and the moon lights the tree in dark mode. On websites the sky follows the visitor's clock instead.
- **Interactive on websites.** The tree bends as people scroll, and drops leaves when they shake their phone.
- **No dependencies.** It's written with Python's standard library only.

## Quick start

Add this line to your profile README and replace `YOUR-NAME` with your GitHub username:

```markdown
![My contribution tree](https://github-contribution-tree.vercel.app/YOUR-NAME)
```

To preview your tree first, open the [tree page](https://github-contribution-tree.vercel.app), enter your username, then choose **Add to my README** or copy the line yourself. The page also shows your profile picture, public details and commits per language.

> [!TIP]
> No profile README yet? [Create a public repository](https://github.com/new) with the same name as your username and tick **Add a README file**.

## Reading the tree

| On the tree | What it means |
|---|---|
| **Branch** | A programming language, named on its tag. Every tree has 8 to 10. |
| **Branch height** | When you started. Your first language is the lowest leafy branch, and your newest is at the top. |
| **Leaf colour** | The language, based on the colour GitHub gives it. |
| **Number of leaves** | Your commits. One commit grows 7 leaves and 100 grow 111, up to 200 on a branch. Very full trees show fewer. |
| **Light to dark leaves** | More commits make darker leaves, up to about 500. |
| **Brown leaves** | You haven't committed in that language for over a year. Leaves fade towards brown and more than half drop. |
| **Bare branch** | You haven't used that language yet. |

Everything comes from GitHub's public API, with no sign-in. Only public repositories count, and forks are left out. A repository's commits are shared between its languages in proportion to how much code each one has.

## GitHub Action

To draw the tree in your own repository instead of using the hosted version, add this file to your profile repository as `.github/workflows/tree.yml`. It redraws the tree every 6 hours.

```yaml
name: Contribution tree
on:
  push: { paths: [.github/workflows/tree.yml] }
  schedule: [{ cron: "23 */6 * * *" }]
  workflow_dispatch:
permissions:
  contents: write
jobs:
  tree:
    runs-on: ubuntu-latest
    steps:
      - uses: sushantshetty09/GitHub-Contribution-Tree@main
```

After the first successful run, add the image to your README:

```html
<img src="https://raw.githubusercontent.com/YOUR-NAME/YOUR-NAME/contribution-tree/tree.svg" width="100%" alt="My contribution tree">
```

| Input | Default | Description |
|---|---|---|
| `username` | Repository owner | Whose tree to draw |
| `token` | `github.token` | Token used to read contributions and save the drawing |
| `branch` | `contribution-tree` | Branch the drawing is saved to. **It is overwritten on every run.** |

## Website component

Copy [`web/github-tree.js`](web/github-tree.js) and your `tree.svg` into your site, then add:

```html
<script src="github-tree.js"></script>
<github-tree src="tree.svg"></github-tree>
```

| Visitor does this | The tree does this |
|---|---|
| Visits by day or by night | The sun or moon moves across the sky, and the shadow turns and stretches with it |
| Scrolls, or moves the cursor over it | Bends as if in the wind |
| Shakes their phone or browser window | Swings and drops leaves |
| Has reduced motion turned on | Stays still |

The sky uses the visitor's own clock, with sunrise at 6:00 and sunset at 18:00. To fix the time, add an hour from 0 to 24: `<github-tree src="tree.svg" hour="21"></github-tree>`.

Phones share motion data only with HTTPS pages, and iPhone visitors must tap the tree once to allow it. GitHub doesn't run scripts in README images, so there the tree sways gently but doesn't react.

## Architecture

<p align="center"><img src="architecture.svg" width="560" alt="When someone opens your profile, the tree website checks the username, counts public commits through the GitHub API, shapes the tree, draws it and sends it back."></p>

### Staying in sync

Every profile loads its tree from the same address, so all of them update without anyone editing a README. A tree is kept for 15 minutes, then redrawn from GitHub the next time someone views it. To keep profiles fast, a viewer may see the previous tree while the new one is drawn. GitHub can also take a while to count new commits, and only counts them on a repository's default branch or `gh-pages`.

### Security and privacy

- Visitors never sign in, and the site only reads public data.
- The server's GitHub token stays on the server and is never sent to visitors.
- Usernames are checked before use, and error details are kept out of the picture.
- Trees contain no scripts, and the tree page has a strict Content Security Policy.
- Recent trees are reused, so repeated requests don't use up GitHub's API limit. If GitHub is down, the last good tree is shown when one is available.

## Development

You need Python 3.11 or newer. There is nothing to install.

```bash
# Draw a sample tree, no token needed
python3 -m tree --data tests/fixtures/veteran.json -o tree.svg

# Draw a real one
GITHUB_TOKEN=your_token python3 -m tree your-name -o tree.svg

# Run the tests
python3 -m unittest
```

| Path | Purpose |
|---|---|
| [`tree/`](tree) | Reads contributions, shapes the tree and draws the SVG |
| [`api/svg.py`](api/svg.py) | Serves `/USERNAME` as an image |
| [`public/`](public) | The tree page |
| [`web/`](web) | The `<github-tree>` website component |
| [`tests/`](tests) | Unit tests and sample data |

## Contributing

Bug reports, ideas and pull requests are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## License

All Rights Reserved. © 2026 Sushant Shetty.

You may run this GitHub Action for your own profile and open pull requests to improve this repository. Copying, modifying, redistributing or republishing the code as your own project needs written permission. See [LICENSE](LICENSE) for the full terms.
