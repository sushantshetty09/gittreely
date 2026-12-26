<div align="center">

# GitHub Contribution Tree

**Your commits, grown into a living tree.**<br>
One branch for every language. More commits, more leaves.

<a href="https://github.com/sushantshetty09/GitHub-Contribution-Tree/stargazers"><img src="https://img.shields.io/github/stars/sushantshetty09/GitHub-Contribution-Tree?style=for-the-badge&label=Stars&labelColor=1d2b22&color=5f8f50" alt="Star count"></a>
<a href="https://github.com/sushantshetty09/GitHub-Contribution-Tree/forks"><img src="https://img.shields.io/github/forks/sushantshetty09/GitHub-Contribution-Tree?style=for-the-badge&label=Forks&labelColor=1d2b22&color=5f8f50" alt="Fork count"></a>
<a href="https://github.com/sushantshetty09/GitHub-Contribution-Tree/issues"><img src="https://img.shields.io/github/issues/sushantshetty09/GitHub-Contribution-Tree?style=for-the-badge&label=Issues&labelColor=1d2b22&color=5f8f50" alt="Open issues"></a>

[**Add it to your profile**](#add-it-to-your-profile) · [How to read it](#how-to-read-it) · [Architecture](#architecture) · [Contributing](#contributing)

<img src="contribution-tree.gif" width="100%" alt="A tree with one branch per programming language. Each branch grows leaves as its commits are counted.">

<sub>Sample data. Your tree is drawn from your own public commits.</sub>

</div>

## Add it to your profile

It takes about two minutes, all in the browser.

**1.** Open your profile repo, the one with the same name as your username. Don't have one? [Create it](https://github.com/new), set it to **Public** and tick **Add a README file**.

**2.** Choose **Add file → Create new file**, name it `.github/workflows/tree.yml`, paste this and commit:

```yaml
name: Contribution tree
on:
  push: { paths: [.github/workflows/tree.yml] }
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

**3.** Wait about a minute, until the **Actions** tab shows a green tick.

**4.** Add this to your `README.md`, with your username in place of both `YOUR-NAME`s:

```html
<img src="https://raw.githubusercontent.com/YOUR-NAME/YOUR-NAME/contribution-tree/tree.svg" width="100%" alt="My contribution tree">
```

That's it. The tree redraws itself every day.

## How to read it

| On the tree | What it means |
|---|---|
| **A branch** | A programming language. Every tree has 8 to 10. |
| **Leaves** | Your commits in that language. More commits, more leaves. |
| **Darker leaves** | You've committed a lot in that language. |
| **Brown leaves** | You haven't used it for a year. |
| **A bare branch** | You haven't used that language yet. |

Only public repos count, and forks are left out. A repo's commits are shared between its languages by how much code each one has.

## Architecture

```mermaid
flowchart TB
    api[("<b>GitHub GraphQL API</b><br/>public commits and languages")]
    subgraph action["GitHub Action, once a day"]
        fetch["<b>fetch.py</b><br/>counts commits<br/>per language"]
        model["<b>model.py</b><br/>shapes the trunk,<br/>branches and leaves"]
        render["<b>render.py</b><br/>draws the<br/>animated SVG"]
        publish["<b>publish.sh</b><br/>saves the drawing"]
        fetch --> model --> render --> publish
    end
    branch[("<b>contribution-tree branch</b><br/>holds the latest drawing")]
    readme["<b>Your profile README</b>"]
    site["<b>Your website</b>"]
    api --> action
    action --> branch
    branch --> readme
    branch -.-> site
```

It's built with Python's standard library only, so there's nothing to install.

## Use it on a website

On a web page the tree also bends when people scroll or move the cursor over it. Copy [`web/github-tree.js`](web/github-tree.js) and your `tree.svg` into your site, then add:

```html
<script src="github-tree.js"></script>
<github-tree src="tree.svg"></github-tree>
```

## Run it locally

You need Python 3.11 or newer.

```bash
GITHUB_TOKEN=your_token python3 -m tree your-name -o tree.svg
python3 -m unittest
```

## Contributing

Ideas, bug reports and pull requests are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md). If you like your tree, a star helps other people find it.

## License

All Rights Reserved — © 2026 Sushant Shetty. See [LICENSE](LICENSE) for full terms.

You may run this GitHub Action for your own profile and open pull requests to help improve this repository, but copying, modifying, redistributing, or republishing the codebase as your own project is not permitted without written permission.
