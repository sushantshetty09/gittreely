# gittreely

[![main](https://img.shields.io/github/actions/workflow/status/sushantshetty09/gittreely/main.yml?branch=main&label=action&style=flat-square)](https://github.com/sushantshetty09/gittreely/actions/workflows/main.yml)
[![Release](https://img.shields.io/github/v/release/sushantshetty09/gittreely?style=flat-square)](https://github.com/sushantshetty09/gittreely/releases/latest)
[![Stars](https://img.shields.io/github/stars/sushantshetty09/gittreely?style=flat-square)](https://github.com/sushantshetty09/gittreely/stargazers)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-5f8f50?style=flat-square)
![No dependencies](https://img.shields.io/badge/dependencies-none-5f8f50?style=flat-square)

Grows an animated tree from a GitHub user's public commits.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/sushantshetty09/gittreely/gittreely-output/tree-dark.svg">
  <img src="https://raw.githubusercontent.com/sushantshetty09/gittreely/gittreely-output/tree.svg" width="100%" alt="An animated tree with one branch per programming language and leaves for the commits in each">
</picture>

Each branch is a language, and its leaves are your commits. The tree sways, drops leaves and shakes, all in one SVG that works in any GitHub README.

## Usage

### GitHub Action

The Action draws your tree on a schedule and saves it to a branch of your own repository. No server is involved.

1. In your profile repository, the one named after your username, add this file as `.github/workflows/tree.yml`:

   ```yaml
   name: tree
   on:
     push: { paths: [.github/workflows/tree.yml] }
     schedule: [{ cron: "23 */12 * * *" }]
     workflow_dispatch:
   permissions:
     contents: write
   jobs:
     tree:
       runs-on: ubuntu-latest
       steps:
         - uses: sushantshetty09/gittreely@v1
   ```

2. After its first run, add this to your README and replace both `YOUR-NAME`s in each address with your username:

   ```html
   <picture>
     <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/YOUR-NAME/YOUR-NAME/gittreely-output/tree-dark.svg">
     <img src="https://raw.githubusercontent.com/YOUR-NAME/YOUR-NAME/gittreely-output/tree.svg" width="100%" alt="My Gittreely tree">
   </picture>
   ```

All inputs are optional:

```yaml
- uses: sushantshetty09/gittreely@v1
  with:
    # whose tree to draw
    github_user_name: ${{ github.repository_owner }}

    # pictures to draw, one per line, with options as a query string
    #  - theme: auto, day or night. auto follows the viewer's light or dark mode
    #  - hour:  the time in the sky, from 0 up to 24
    outputs: |
      tree.svg?theme=day
      tree-dark.svg?theme=night
      sunset.svg?hour=17.5

    # branch the pictures are saved to. It is overwritten on every run!
    # leave it empty to only draw them, then use the "folder" output of this step
    branch: gittreely-output
```

### Image link

Nothing to set up, but it depends on a hosted server. In return, the sky follows your local time:

```markdown
![My Gittreely tree](https://github-contribution-tree.vercel.app/YOUR-NAME?utc=5.5)
```

`utc` is your time zone's offset from UTC in hours. The [demo](https://sushantshetty09.github.io/gittreely/) fills it in for you.

### Interactive demo

[sushantshetty09.github.io/gittreely](https://sushantshetty09.github.io/gittreely/)

Type a username to see their tree, or open `sushantshetty09.github.io/gittreely/YOUR-NAME`.

### Command line

```sh
GITHUB_TOKEN=... PYTHONPATH=packages python3 -m gittreely YOUR-NAME --outputs "tree.svg?theme=night"
```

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

Only public repositories count, and forks are left out. A repository's commits are shared between its languages in proportion to how much code each one has.

## Implementation

| Package | What it does |
|---|---|
| [gittreely](packages/gittreely) | Counts the commits, shapes the tree and draws the SVG |
| [action](packages/action) | Saves the pictures to a branch |
| [demo](packages/demo) | The website |
| [github-tree](packages/github-tree) | A web component that makes the tree react to scrolling and shaking |

[`action.yml`](action.yml) must stay in the top folder for GitHub, and [`api/`](api) and [`vercel.json`](vercel.json) for the image link server.

## Contributing

Bug reports, ideas and pull requests are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## License

[All Rights Reserved](LICENSE). © 2026 Sushant Shetty. Not affiliated with GitHub.
