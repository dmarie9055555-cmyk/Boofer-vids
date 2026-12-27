#!/bin/bash
# Puts finished videos (each under 95 MB) on the "media" branch (or $BRANCH) as ONE fresh commit, so the repository stays small.
# Usage: publish_media.sh a.mp4 [b.mp4 ...]   Include every video whose post has not gone live yet: the others are dropped.
set -e
B=${BRANCH:-media}
U=https://github.com/dmarie9055555-cmyk/boofer-vids; D=$(mktemp -d); cp "$@" "$D"; cd "$D"; git init -q -b "$B"; git add -A; git commit -qm "Videos waiting to post"; git push -f "$U" "$B"
for f in *.*; do echo "https://raw.githubusercontent.com/dmarie9055555-cmyk/boofer-vids/$B/$f"; done
