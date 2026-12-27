# demo

The website: [sushantshetty09.github.io/gittreely](https://sushantshetty09.github.io/gittreely/)

```sh
python3 packages/demo/build.py _site   # build it for GitHub Pages
```

Set `GITHUB_TOKEN` to draw the example trees while building, so they open at once.

| File | What it does |
|---|---|
| [`app.js`](public/app.js) | Shows a tree and the person behind it |
| [`cache.js`](public/cache.js) | Keeps trees and profiles in the browser, so they open faster next time |
| [`plant.js`](public/plant.js) | Fills in the workflow and README lines for the visitor |

GitHub Pages can only serve files, so a small server draws the preview for any other username. Its address is `SERVER` in `app.js` and [`build.py`](build.py). README pictures never use it.
