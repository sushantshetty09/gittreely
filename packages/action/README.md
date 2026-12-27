# action

The part of the GitHub Action that saves the pictures. [`action.yml`](../../action.yml) draws them first, with [gittreely](../gittreely).

[`publish.sh`](publish.sh) puts them on a branch of their own with a single commit, so your main branch's history stays clean. It overwrites that branch every time, and refuses to touch the default branch.
