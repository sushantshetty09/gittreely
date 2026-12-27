# gittreely

Turns a GitHub username into an SVG tree. Python standard library only.

## Implementation

1. **Fetch.** [`fetch.py`](fetch.py) reads public commits year by year from GitHub's GraphQL API, and shares each repository's commits between its languages.
2. **Shape.** [`model.py`](model.py) grows a trunk, branches, twigs and leaves. The username is the random seed, so a person always gets the same tree.
3. **Draw.** [`render.py`](render.py) writes one SVG, animated with CSS because README images can't run scripts.
4. **Light.** [`sky.py`](sky.py) moves the sun and moon in real time, from the hour the picture was drawn for.

[`outputs.py`](outputs.py) reads the list of pictures and their options.
