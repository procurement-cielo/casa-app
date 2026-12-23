#!/bin/bash
# Arma la app del celular (página + widget). Usa la misma llave de privado/.
set -e
cd "$(dirname "$0")"; unset JAVA_TOOL_OPTIONS; J=/usr/lib/android-sdk/platforms/android-23/android.jar; O=out/cel; rm -rf $O; mkdir -p $O/{gen,c}
aapt package -f -m -J $O/gen -M celular-app/AndroidManifest.xml -S celular-app/res -I $J
javac -nowarn -source 8 -target 8 -bootclasspath $J -cp $J -encoding UTF-8 -d $O/c $O/gen/casa/celular/R.java celular-app/src/*.java 2>&1 | grep -vE "warning|Picked|^Note" || true
(cd $O && dalvik-exchange --dex --output=classes.dex c 2>&1 | grep -v Picked || true)
aapt package -f -M celular-app/AndroidManifest.xml -S celular-app/res -I $J -F $O/u.apk; (cd $O && aapt add u.apk classes.dex >/dev/null); zipalign -f 4 $O/u.apk $O/z.apk
apksigner sign --ks privado/casa.jks --ks-pass pass:casacasa --min-sdk-version 23 --out out/CasaCelular.apk $O/z.apk 2>/dev/null; apksigner verify --min-sdk-version 23 out/CasaCelular.apk 2>/dev/null && ls -l out/CasaCelular.apk
