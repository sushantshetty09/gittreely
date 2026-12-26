<div align="center">

# GitHub Contribution Tree

**Your commits, grown into a living tree.**<br>
One branch for every language. More commits, more leaves.

<a href="https://github.com/sushantshetty09/GitHub-Contribution-Tree/stargazers"><img src="https://img.shields.io/github/stars/sushantshetty09/GitHub-Contribution-Tree?style=for-the-badge&label=Stars&labelColor=1d2b22&color=5f8f50" alt="Star count"></a>
<a href="https://github.com/sushantshetty09/GitHub-Contribution-Tree/forks"><img src="https://img.shields.io/github/forks/sushantshetty09/GitHub-Contribution-Tree?style=for-the-badge&label=Forks&labelColor=1d2b22&color=5f8f50" alt="Fork count"></a>
<a href="https://github.com/sushantshetty09/GitHub-Contribution-Tree/issues"><img src="https://img.shields.io/github/issues/sushantshetty09/GitHub-Contribution-Tree?style=for-the-badge&label=Issues&labelColor=1d2b22&color=5f8f50" alt="Open issues"></a>

[**Add it to your profile**](#add-it-to-your-profile) · [How to read it](#how-to-read-it) · [Architecture](#architecture) · [Contributing](#contributing)

<img src="contribution-tree.gif" width="600" alt="A tree with one branch per programming language. Each branch grows leaves as its commits are counted.">

*Sample data. Your tree is drawn from your own public commits.*

</div>

## Add it to your profile

**1.** Copy this line and change `YOUR-NAME` to your GitHub username:

```markdown
![My contribution tree](https://github-contribution-tree.vercel.app/YOUR-NAME)
```

**2.** Paste it into your profile README. That's it.

Want to see your tree first? [**Open the tree page**](https://github-contribution-tree.vercel.app), type your username and tap **Copy**.

> No profile README yet? [Create a public repo](https://github.com/new) with the same name as your username and tick **Add a README file**.

<details>
<summary>Prefer to run it in your own repo?</summary>
<br>

Add this file to your profile repo as `.github/workflows/tree.yml`. It redraws the tree every day.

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

When the **Actions** tab shows a green tick, add this to your README:

```html
<img src="https://raw.githubusercontent.com/YOUR-NAME/YOUR-NAME/contribution-tree/tree.svg" width="100%" alt="My contribution tree">
```

</details>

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

<p align="center"><img src="architecture.svg" width="600" alt="Architecture: when someone opens your profile, the tree website checks the username, counts public commits through the GitHub API, shapes the tree, draws it and sends it back."></p>

It's built with Python's standard library only. A finished tree is kept for 6 hours, so profiles load quickly.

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
