#!/bin/bash
# Arma el APK. Solo hace falta cuando cambia android/. Requiere la carpeta privado/ (no está en GitHub).
# apt: aapt apksigner dalvik-exchange libandroid-23-java zipalign
set -e
cd "$(dirname "$0")"; unset JAVA_TOOL_OPTIONS; ID=$(cat privado/id); J=/usr/lib/android-sdk/platforms/android-23/android.jar
rm -rf out; mkdir -p out/{src,c,s,a}; cp web/* privado/privado.js out/a/; cp -r android/res out/res
sed "s/casa\.app/$ID/" android/AndroidManifest.xml > out/AndroidManifest.xml; for f in android/src/*.java; do sed "s/^package casa\.app;/package $ID;/" $f > out/src/$(basename $f); done
javac -nowarn -source 8 -target 8 -bootclasspath $J -d out/s android/stub/android/webkit/*.java 2>/dev/null
javac -nowarn -source 8 -target 8 -bootclasspath $J -cp $J:out/s -encoding UTF-8 -d out/c out/src/*.java 2>&1 | grep -vE "warning|Picked|^Note" || true
(cd out && dalvik-exchange --dex --output=classes.dex c 2>&1 | grep -v Picked || true)
aapt package -f -M out/AndroidManifest.xml -S out/res -A out/a -I $J -F out/u.apk
(cd out && aapt add u.apk classes.dex >/dev/null); zipalign -f 4 out/u.apk out/z.apk
apksigner sign --ks privado/casa.jks --ks-pass pass:casacasa --min-sdk-version 23 --out out/Casa.apk out/z.apk 2>/dev/null
apksigner verify --min-sdk-version 23 out/Casa.apk 2>/dev/null && ls -l out/Casa.apk
