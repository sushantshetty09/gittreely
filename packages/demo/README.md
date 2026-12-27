# demo

The website: [sushantshetty09.github.io/gittreely](https://sushantshetty09.github.io/gittreely/)

```sh
python3 packages/demo/build.py _site   # build it for GitHub Pages
```

GitHub Pages can only serve files, so the page asks the image link server ([`api/svg.py`](../../api/svg.py)) for each tree. Its address is `SERVER` in [`app.js`](public/app.js) and [`build.py`](build.py).
