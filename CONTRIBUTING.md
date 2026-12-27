# Contributing

You need Python 3.11 or newer. There is nothing to install.

```bash
PYTHONPATH=packages python3 -m gittreely --data tests/fixtures/veteran.json   # draws tree.svg; open it in a browser
python3 -m unittest   # run the tests
```

| File | What it does |
|---|---|
| `packages/gittreely/fetch.py` | Reads public contributions from GitHub |
| `packages/gittreely/model.py` | Decides the shape: trunk, branches, leaves |
| `packages/gittreely/render.py` | Draws the animated SVG |
| `packages/gittreely/sky.py` | Moves the sun and moon in README pictures |
| `packages/action`, `action.yml` | The GitHub Action |
| `packages/demo` | The website |
| `packages/github-tree/github-tree.js` | Makes the tree react to scrolling, the cursor and shaking on websites |

## Before you open a pull request

- Run the tests, and look at the drawing in light and dark mode.
- Keep the SVG free of scripts, because GitHub shows it as an image.
- Keep it to the Python standard library.
- If you change how the tree looks, add a screenshot to the pull request.

## Releasing

Change `__version__` in `packages/gittreely/__init__.py`, then push a matching tag such as `v1.0.1`. The release workflow publishes it and moves `v1`, so everyone using `@v1` gets the update.

## License

This project is **All Rights Reserved** — see [LICENSE](LICENSE). Forking is permitted only to prepare pull requests and report issues for this repository, not to copy or redistribute the project separately. By submitting a pull request, you agree to grant the copyright holder a perpetual, royalty-free license to include your contribution under the repository's license.
