# github-tree

A web component that brings the tree to life on your own website.

Copy [`github-tree.js`](github-tree.js) and your `tree.svg` into your site, then add:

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

Phones share motion data only with HTTPS pages, and iPhone visitors must tap the tree once to allow it. GitHub doesn't run scripts in README images, so there the tree sways and shakes on a timer but doesn't react.
