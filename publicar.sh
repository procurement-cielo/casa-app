#!/bin/bash
# Prueba, sube el número de versión y publica la interfaz. La tablet la recoge sola en unos 5 a 10 minutos.
# Uso: ./publicar.sh "qué cambió" [versión nativa mínima]
set -e
cd "$(dirname "$0")"; git pull -q --rebase --autostash origin main   # otro chat también guarda cosas en este repositorio (meli/)
V=$(( $(head -1 web/version.txt 2>/dev/null | cut -d' ' -f2 || echo 0) + 1 )); M=${2:-2}
node --check web/app.js; R=$(python3 pruebas/tableta.py 2>&1); echo "$R" | grep -qiE "ERR |Traceback" && { echo "$R"; exit 1; }
if [ -f privado/privado.js ] && grep -rqF "$(sed -n 's/.*;P:\([^;]*\);.*/\1/p' privado/privado.js | head -1)" web android pruebas *.md *.sh; then echo "Hay un dato privado en el código"; exit 1; fi
{ echo "version $V"; echo "nativa $M"; for f in web/*; do n=$(basename $f); [ $n = version.txt ] || echo "$n $(sha256sum $f | cut -d' ' -f1)"; done; } > out.tmp; mv out.tmp web/version.txt
git add -A; git commit -qm "Versión $V: ${1:-cambios}"; git push -q origin HEAD:main; ./pagina.sh; echo "Publicada la versión $V"
