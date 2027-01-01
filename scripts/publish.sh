#!/usr/bin/env bash
# Copy the generated images from the given folders into the "output" branch. Needs REMOTE, the repository address.
set -euo pipefail

site=$(mktemp -d)
if ! git clone --quiet --depth 1 --branch output "$REMOTE" "$site" 2>/dev/null; then
  git init --quiet --initial-branch output "$site"  # first run: the branch does not exist yet
  git -C "$site" remote add origin "$REMOTE"
fi
for folder in "$@"; do
  if [ -d "$folder" ]; then cp -R "$folder"/. "$site"/; fi
done
touch "$site/.nojekyll"
cd "$site"
git add --all
if git diff --cached --quiet; then
  echo "Nothing changed."
  exit 0
fi
git -c user.name="github-actions[bot]" -c user.email="41898282+github-actions[bot]@users.noreply.github.com" \
  commit --quiet --message "Update profile images [skip ci]"
git push --quiet origin output
echo "Published: $(ls | tr '\n' ' ')"
