#!/usr/bin/env bash
# Puts the drawing on its own branch, so the main branch history stays clean.
set -euo pipefail
if [ "$BRANCH" = "$DEFAULT_BRANCH" ]; then
  echo "::error::'$BRANCH' is the default branch. This branch is overwritten on every run, so choose another name."; exit 1
fi
work=$(mktemp -d)
cp "$OUTPUT" "$work/"
cd "$work"
git init -q -b "$BRANCH"
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git add -A
git commit -q -m "Update contribution tree"
auth=$(printf 'x-access-token:%s' "$GITHUB_TOKEN" | base64 | tr -d '\n')
git -c http.extraheader="AUTHORIZATION: basic $auth" push -q -f "$GITHUB_SERVER_URL/$GITHUB_REPOSITORY.git" "$BRANCH:$BRANCH"
