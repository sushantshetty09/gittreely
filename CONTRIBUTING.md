# Contributing

You need Python 3.11 or newer. There is nothing to install.

```bash
python3 -m tree --data tests/fixtures/veteran.json -o tree.svg   # draw a sample, then open it in a browser
python3 -m unittest                                              # run the tests
```

| File | What it does |
|---|---|
| `tree/fetch.py` | Reads public contributions from GitHub |
| `tree/model.py` | Decides the shape: trunk, branches, leaves |
| `tree/render.py` | Draws the animated SVG |
| `web/github-tree.js` | Makes the tree react to scrolling and the cursor on websites |

## Before you open a pull request

- Run the tests, and look at the drawing in light and dark mode.
- Keep the SVG free of scripts, because GitHub shows it as an image.
- Keep it to the Python standard library.
- If you change how the tree looks, add a screenshot to the pull request.
