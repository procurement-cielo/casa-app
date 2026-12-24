#!/bin/bash
# Publica la página del celular en la rama gh-pages (la que sirve GitHub Pages). La llama publicar.sh.
set -e
cd "$(dirname "$0")"; export GIT_INDEX_FILE="$PWD/.git/pagina-index"; git read-tree --empty
for f in .nojekyll celular/* meli/* web/jost.woff2; do git update-index --add --cacheinfo "100644,$(git hash-object -w "$f"),$f"; done
A=$(git write-tree); unset GIT_INDEX_FILE; P=
if git fetch -q origin gh-pages 2>/dev/null; then P=$(git rev-parse FETCH_HEAD); fi
if [ -n "$P" ] && [ "$(git rev-parse "$P^{tree}")" = "$A" ]; then exit 0; fi
git push -q origin "$(git commit-tree "$A" ${P:+-p "$P"} -m "Página del celular")":refs/heads/gh-pages; echo "Página del celular al día"
