package casa.app;

import android.Manifest;
import android.app.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.media.MediaRecorder;
import android.net.wifi.WifiManager;
import android.os.*;
import android.text.InputType;
import android.view.*;
import android.webkit.*;
import android.widget.*;
import java.io.*;
import java.net.*;
import java.util.concurrent.*;
import org.json.*;

public class Main extends Activity {
    static final String ORIGEN = "https://casa.local/";
    static final int NATIVA = 10;   // subir solo cuando cambia el código Java
    static final String ACTUALIZA = "https://raw.githubusercontent.com/procurement-cielo/casa-app/main/web/";
    final Handler reloj = new Handler(Looper.getMainLooper()); volatile Ota ota;
    WebView w; Vibrator vib; SharedPreferences prefs;
    final ExecutorService wiim = Executors.newSingleThreadExecutor(), nube = Executors.newFixedThreadPool(2);
    final ExecutorService blue = Executors.newSingleThreadExecutor(); volatile Sub sub;
    FrameLayout marco; WebView tv; PermissionRequest espera; Runnable traMic; String espSub;

    @Override public void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON | WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED | WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON | WindowManager.LayoutParams.FLAG_DISMISS_KEYGUARD);
        vib = (Vibrator) getSystemService(VIBRATOR_SERVICE); prefs = getSharedPreferences("claves", MODE_PRIVATE);
        int inc = 0; try { BufferedReader b2 = new BufferedReader(new InputStreamReader(getAssets().open("version.txt"))); inc = Integer.parseInt(b2.readLine().trim().split("\\s+")[1]); b2.close(); } catch (Exception e) { }
        ota = new Ota(new File(getFilesDir(), "ota"), ACTUALIZA, NATIVA, inc); ota.aplicar();
        w = new WebView(this); w.setBackgroundColor(Color.rgb(11, 10, 8)); w.setOverScrollMode(View.OVER_SCROLL_NEVER); w.setHapticFeedbackEnabled(false);
        w.setOnLongClickListener(new View.OnLongClickListener() { public boolean onLongClick(View v) { return !(w.getHitTestResult().getType() == WebView.HitTestResult.EDIT_TEXT_TYPE); } });
        WebSettings s = w.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setMediaPlaybackRequiresUserGesture(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_ALWAYS_ALLOW); s.setTextZoom(100); s.setAllowFileAccess(false); s.setAllowContentAccess(false);
        sub = new Sub(this, new Sub.Oyente() {
            public void llega(final String h) { runOnUiThread(new Runnable() { public void run() { w.evaluateJavascript("window.subLlega && subLlega('" + h + "')", null); } }); }
            public void cae() { runOnUiThread(new Runnable() { public void run() { w.evaluateJavascript("window.subCae && subCae()", null); } }); }
        });
        w.addJavascriptInterface(new Puente(), "Nat");
        w.setWebViewClient(new WebViewClient() {
            // La app vive en un origen https ficticio: así la cámara funciona y nada sale a la red
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                String u = r.getUrl().toString(); if (!u.startsWith(ORIGEN)) return null;
                String f = r.getUrl().getPath().substring(1); if (f.isEmpty()) f = "index.html";
                String t = f.endsWith(".css") ? "text/css" : f.endsWith(".svg") ? "image/svg+xml" : f.endsWith(".png") ? "image/png" : f.endsWith(".jpg") ? "image/jpeg" : f.endsWith(".js") ? "text/javascript" : f.endsWith(".woff2") ? "font/woff2" : "text/html";
                try { File n = ota.archivo(f); return new WebResourceResponse(t, "utf-8", n != null ? new FileInputStream(n) : getAssets().open(f)); }
                catch (IOException e) { return new WebResourceResponse("text/plain", "utf-8", 404, "Not found", null, new ByteArrayInputStream(new byte[0])); }
            }
            // Android 8+: si el motor web se cae tras días encendido, la app se rehace sola
            public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { recreate(); return true; }
            @Override public boolean shouldOverrideUrlLoading(WebView v, String u) { return !u.startsWith(ORIGEN); }
        });
        w.setWebChromeClient(new WebChromeClient() {
            @Override public void onPermissionRequest(final PermissionRequest r) {
                runOnUiThread(new Runnable() { public void run() {
                    boolean cam = false, mic = false; for (String x : r.getResources()) { cam |= x.equals(PermissionRequest.RESOURCE_VIDEO_CAPTURE); mic |= x.equals(PermissionRequest.RESOURCE_AUDIO_CAPTURE); }
                    if (cam == mic || !ORIGEN.startsWith(r.getOrigin().toString().replaceAll("/$", ""))) { r.deny(); return; }   // de a uno
                    String p = cam ? Manifest.permission.CAMERA : Manifest.permission.RECORD_AUDIO;
                    if (tiene(p)) r.grant(r.getResources()); else { if (espera != null) espera.deny(); espera = r; requestPermissions(new String[] { p }, 1); }
                } });
            }
        });
        marco = new FrameLayout(this); marco.setBackgroundColor(Color.rgb(11, 10, 8)); marco.addView(w, new FrameLayout.LayoutParams(-1, -1)); setContentView(marco); cargar(); mira(getIntent()); Puerta.avisa = avPuerta; Puerta.retoma(this);
        reloj.postDelayed(new Runnable() { public void run() { revisar(null); reloj.postDelayed(this, 5 * 60000); } }, 20000);
    }

    final Runnable avPuerta = new Runnable() { public void run() { if (w != null) w.evaluateJavascript("window.puertaLlega && puertaLlega()", null); } };
    final Runnable vigila = new Runnable() { public void run() { if (ota.revertir()) cargar(); } };
    void cargar() { tvCierra(); reloj.removeCallbacks(vigila); reloj.postDelayed(vigila, 30000); w.clearCache(true); w.loadUrl(ORIGEN + "index.html"); }
    void revisar(final String id) { nube.execute(new Runnable() { public void run() {
        String t; boolean ok = true; try { int v = ota.buscar(); t = v > 0 ? "Versión " + v + " lista. Se aplica en un momento." : "Ya tienen la última versión."; if (v > 0) runOnUiThread(new Runnable() { public void run() { w.evaluateJavascript("window.otaLista && otaLista()", null); } }); }
        catch (Exception e) { ok = false; t = e instanceof UnknownHostException ? "No hay internet." : e.getMessage(); }
        if (id != null) cb(id, ok, t);
    } }); }

    /** Ventana de los videos: aparte, con otro origen y sin el puente. YouTube no puede tocar el WiiM, las claves ni la cámara. */
    static final String TV = "https://tv.casa.local/";
    void tvCierra() { if (tv == null) return; WebView v = tv; tv = null; marco.removeView(v); v.destroy(); }
    void tvPone(int x, int y, int an, int al) {
        if (tv == null) {
            /* transparente, para verse redonda, y sin tacto: los dedos le llegan a la página de Casa, que está debajo */ tv = new WebView(this) { @Override public boolean dispatchTouchEvent(MotionEvent e) { return false; } }; tv.setBackgroundColor(Color.TRANSPARENT); tv.setFocusable(false); tv.setOverScrollMode(View.OVER_SCROLL_NEVER); tv.setHapticFeedbackEnabled(false);
            WebSettings s = tv.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setMediaPlaybackRequiresUserGesture(false); s.setAllowFileAccess(false); s.setAllowContentAccess(false); s.setGeolocationEnabled(false); s.setJavaScriptCanOpenWindowsAutomatically(false);
            tv.setWebChromeClient(new WebChromeClient());
            tv.setWebViewClient(new WebViewClient() {
                @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                    if (!r.getUrl().toString().startsWith(TV)) return null;
                    try { if (r.getUrl().getPath().equals("/video.html")) { File n = ota.archivo("video.html"); return new WebResourceResponse("text/html", "utf-8", n != null ? new FileInputStream(n) : getAssets().open("video.html")); } } catch (IOException e) { }
                    return new WebResourceResponse("text/plain", "utf-8", 404, "Not found", null, new ByteArrayInputStream(new byte[0]));
                }
                @Override public boolean shouldOverrideUrlLoading(WebView v, String u) { return !u.startsWith(TV); }
                public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { if (v == tv) tvCierra(); return true; }
            });
            marco.addView(tv, new FrameLayout.LayoutParams(an, al)); tv.loadUrl(TV + "video.html");
        }
        FrameLayout.LayoutParams p = new FrameLayout.LayoutParams(an, al); p.gravity = Gravity.TOP | Gravity.LEFT; p.leftMargin = x; p.topMargin = y; tv.setLayoutParams(p); tv.setVisibility(View.VISIBLE);
    }

    boolean tiene(String p) { return checkSelfPermission(p) == PackageManager.PERMISSION_GRANTED; }
    @Override public void onRequestPermissionsResult(int c, String[] p, int[] g) {
        boolean ok = g.length > 0 && g[0] == PackageManager.PERMISSION_GRANTED;
        if (c == 1 && espera != null) { if (ok) espera.grant(espera.getResources()); else espera.deny(); espera = null; }
        if (c == 3 && espSub != null) { String id = espSub; espSub = null; permSub(id, false); }
        if (c == 2 && traMic != null) { Runnable r = traMic; traMic = null; r.run(); }
    }
    @Override public void onWindowFocusChanged(boolean f) { super.onWindowFocusChanged(f); if (f) w.setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION); }
    @Override public void onBackPressed() { }
    @Override protected void onPause() { super.onPause(); w.onPause(); if (tv != null) tv.onPause(); }
    @Override protected void onResume() { super.onResume(); w.onResume(); if (tv != null) tv.onResume(); }
    @Override protected void onDestroy() { if (Puerta.avisa == avPuerta) Puerta.avisa = null; blue.shutdownNow(); sub.cierra(); reloj.removeCallbacksAndMessages(null); wiim.shutdownNow(); nube.shutdownNow(); tvCierra(); w.destroy(); super.onDestroy(); }

    void cb(final String id, final boolean ok, final String t) {
        final String js = "natCb(" + JSONObject.quote(id) + "," + ok + "," + JSONObject.quote(t == null ? "Error" : t).replace("\u2028", " ").replace("\u2029", " ") + ")";
        runOnUiThread(new Runnable() { public void run() { w.evaluateJavascript(js, null); } });
    }
    /** Vuelta del inicio de sesión de Spotify: casa-pared-app://spotify?code=… */
    volatile String vuelta = "";
    void mira(Intent i) { if (i != null && i.getData() != null && "casa-pared-app".equals(i.getData().getScheme()) && "spotify".equals(i.getData().getHost())) { vuelta = i.getData().toString(); i.setData(null); w.evaluateJavascript("window.spotifyVuelve && spotifyVuelve()", null); } }
    @Override protected void onNewIntent(Intent i) { super.onNewIntent(i); mira(i); }
    /** Buscar por Bluetooth pide el permiso de ubicación, y desde Android 12 también el de equipos cercanos. */
    void permSub(String id, boolean pide) {
        java.util.List<String> f = new java.util.ArrayList<String>(); boolean ubi = tiene(Manifest.permission.ACCESS_FINE_LOCATION) || tiene(Manifest.permission.ACCESS_COARSE_LOCATION);
        if (!ubi) { f.add(Manifest.permission.ACCESS_FINE_LOCATION); f.add(Manifest.permission.ACCESS_COARSE_LOCATION); }
        if (Build.VERSION.SDK_INT >= 31) for (String p : new String[] { "android.permission.BLUETOOTH_SCAN", "android.permission.BLUETOOTH_CONNECT" }) if (!tiene(p)) f.add(p);
        if (f.isEmpty() || (!pide && ubi)) {
            int modo = 1; try { modo = android.provider.Settings.Secure.getInt(getContentResolver(), "location_mode"); } catch (Exception e) { }
            cb(id, modo != 0, modo != 0 ? "ok" : "Enciendan la Ubicación de la tablet: Android la exige para buscar por Bluetooth.");
        } else if (pide) { espSub = id; requestPermissions(f.toArray(new String[0]), 3); } else cb(id, false, "Falta el permiso de ubicación. Android lo exige para buscar por Bluetooth.");
    }
    interface Tarea { String run() throws Exception; }
    void corre(ExecutorService e, final String id, final Tarea t) {
        e.execute(new Runnable() { public void run() { try { cb(id, true, t.run()); } catch (Exception x) { cb(id, false, x instanceof UnknownHostException ? "No hay internet." : x instanceof SocketTimeoutException ? "Se tardó demasiado en responder." : x.getMessage()); } } });
    }

    class Puente {
        /** Abre la página de permiso de Spotify en el navegador. No acepta ninguna otra dirección. */
        @JavascriptInterface public void entrar(final String u) { if (u.startsWith("https://accounts.spotify.com/authorize?")) runOnUiThread(new Runnable() { public void run() { try { startActivity(new Intent(Intent.ACTION_VIEW, android.net.Uri.parse(u))); } catch (ActivityNotFoundException e) { } } }); }
        @JavascriptInterface public String vuelta() { String v = vuelta; vuelta = ""; return v; }
        /** Abre la app de Spotify si está instalada. */
        @JavascriptInterface public boolean abre() { final Intent i = getPackageManager().getLaunchIntentForPackage("com.spotify.music"); if (i == null) return false; runOnUiThread(new Runnable() { public void run() { startActivity(i); } }); return true; }
        /** Llavín: "listo", "permiso" (falta dejar leer avisos) o "app" (falta instalar EZVIZ). */
        @JavascriptInterface public String puertaEs() { return Puerta.app(Main.this) == null ? "app" : Puerta.permiso(Main.this) ? "listo" : "permiso"; }
        @JavascriptInterface public String puertaLee() { return Puerta.saca(); }
        @JavascriptInterface public void puertaPide() { runOnUiThread(new Runnable() { public void run() { try { startActivity(new Intent("android.settings.ACTION_NOTIFICATION_LISTENER_SETTINGS")); } catch (Exception e) { } } }); }
        @JavascriptInterface public boolean puertaApp() { Intent a = Puerta.app(Main.this); final Intent i = a != null ? a : new Intent(Intent.ACTION_VIEW, android.net.Uri.parse("market://search?q=EZVIZ&c=apps")); runOnUiThread(new Runnable() { public void run() { try { startActivity(i); } catch (Exception e) { } } }); return a != null; }
        /** Abre la app oficial de cada cosa. Solo estas cuatro. Si no está instalada, no hace nada y devuelve false. */
        @JavascriptInterface public boolean appAbre(String k) {
            String p = "tapo".equals(k) ? "com.tplink.iot" : "alexa".equals(k) ? "com.amazon.dee.app" : "wiim".equals(k) ? "com.linkplay.wiimhome" : null; final Intent i = "ezviz".equals(k) ? Puerta.app(Main.this) : p == null ? null : getPackageManager().getLaunchIntentForPackage(p);
            if (i == null) return false; runOnUiThread(new Runnable() { public void run() { try { startActivity(i); } catch (Exception e) { } } }); return true;
        }
        /** Lista de canciones de un álbum (catálogo público de iTunes). Solo acepta un número. */
        @JavascriptInterface public void disco(String id, final String album) { corre(nube, id, new Tarea() { public String run() throws Exception {
            if (!album.matches("\\d{3,15}")) throw new IOException("Álbum inválido.");
            return Net.leer((HttpURLConnection) new URL("https://itunes.apple.com/lookup?id=" + album + "&entity=song&limit=200").openConnection(), 10000);
        } }); }
        @JavascriptInterface public void subPermiso(final String id) { runOnUiThread(new Runnable() { public void run() { permSub(id, true); } }); }
        @JavascriptInterface public void subBusca(String id) { corre(blue, id, new Tarea() { public String run() throws Exception { return sub.busca(); } }); }
        @JavascriptInterface public void subAbre(String id, final String mac) { corre(blue, id, new Tarea() { public String run() throws Exception { return sub.abre(mac); } }); }
        @JavascriptInterface public void subManda(String id, final String hex) { corre(blue, id, new Tarea() { public String run() throws Exception { return sub.manda(hex); } }); }
        @JavascriptInterface public void subCierra() { blue.execute(new Runnable() { public void run() { sub.cierra(); } }); }
        /** Medidas en puntos de la página. Con ancho 0 se esconde sin cerrarse. */
        @JavascriptInterface public void tvAbre(final float x, final float y, final float an, final float al) { runOnUiThread(new Runnable() { public void run() { float k = getResources().getDisplayMetrics().density; if (an <= 0) { if (tv != null) tv.setVisibility(View.INVISIBLE); } else tvPone(Math.round(x * k), Math.round(y * k), Math.round(an * k), Math.round(al * k)); } }); }
        @JavascriptInterface public boolean tvClara() { return true; }
        @JavascriptInterface public void tvFuera() { runOnUiThread(new Runnable() { public void run() { tvCierra(); } }); }
        @JavascriptInterface public void tvDi(final String id, final String js) { runOnUiThread(new Runnable() { public void run() { if (tv == null) { cb(id, false, "cerrado"); return; } tv.evaluateJavascript(js, new ValueCallback<String>() { public void onReceiveValue(String v) { cb(id, true, v); } }); } }); }
        /** Esta versión nativa permite que la pantalla use el micrófono para el ritmo. */
        @JavascriptInterface public boolean oye() { return true; }
        @JavascriptInterface public int version() { return ota.version(); }
        @JavascriptInterface public void arranco() { ota.arranco(); }
        @JavascriptInterface public void actualizar(String id) { revisar(id); }
        @JavascriptInterface public void aplicar() { runOnUiThread(new Runnable() { public void run() { if (ota.aplicar()) cargar(); } }); }
        @JavascriptInterface public void haptic(int ms) { if (vib == null || !vib.hasVibrator()) return; if (Build.VERSION.SDK_INT >= 26) try { Class<?> e = Class.forName("android.os.VibrationEffect"); Object o = e.getMethod("createOneShot", long.class, int.class).invoke(null, (long) ms, 255); Vibrator.class.getMethod("vibrate", e).invoke(vib, o); return; } catch (Exception x) { } vib.vibrate(ms); }
        @JavascriptInterface public boolean hasVib() { return vib != null && vib.hasVibrator(); }
        @JavascriptInterface public void bright(final float v) { runOnUiThread(new Runnable() { public void run() { WindowManager.LayoutParams p = getWindow().getAttributes(); if (p.screenBrightness != v) { p.screenBrightness = v; getWindow().setAttributes(p); } } }); }
        @JavascriptInterface public boolean hasKey(String k) { return !prefs.getString(k, "").isEmpty(); }

        /** Las claves se escriben en un diálogo nativo y nunca pasan por la página. */
        @JavascriptInterface public void setKey(final String k) { runOnUiThread(new Runnable() { public void run() {
            final EditText e = new EditText(Main.this); e.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_PASSWORD); e.setHint(hasKey(k) ? "Ya hay una clave guardada" : "Pegá la clave aquí");
            new AlertDialog.Builder(Main.this).setTitle(k.equals("claude") ? "Clave de la API de Claude" : "Clave de AudD").setView(e)
                .setPositiveButton("Guardar", new DialogInterface.OnClickListener() { public void onClick(DialogInterface d, int i) { String v = e.getText().toString().trim(); if (!v.isEmpty()) prefs.edit().putString(k, v).apply(); w.evaluateJavascript("keySaved()", null); } })
                .setNeutralButton("Borrar", new DialogInterface.OnClickListener() { public void onClick(DialogInterface d, int i) { prefs.edit().remove(k).apply(); w.evaluateJavascript("keySaved()", null); } })
                .setNegativeButton("Cancelar", null).show();
        } }); }

        @JavascriptInterface public void wiim(String id, final String ip, final String cmd) { corre(wiim, id, new Tarea() { public String run() throws Exception { return Net.wiim(ip, cmd, 2500); } }); }

        @JavascriptInterface public void scan(String id) { corre(nube, id, new Tarea() { public String run() throws Exception {
            int a = ((WifiManager) getApplicationContext().getSystemService(WIFI_SERVICE)).getConnectionInfo().getIpAddress();
            if (a == 0) throw new IOException("La tablet no está conectada al Wi-Fi.");
            final String red = (a & 255) + "." + (a >> 8 & 255) + "." + (a >> 16 & 255) + "."; ExecutorService p = Executors.newFixedThreadPool(48); CompletionService<String> cs = new ExecutorCompletionService<String>(p);
            try {
                for (int i = 1; i < 255; i++) { final String ip = red + i; cs.submit(new Callable<String>() { public String call() { try { return new JSONObject(Net.wiim(ip, "getStatusEx", 900)).has("uuid") ? ip : null; } catch (Exception e) { return null; } } }); }
                for (int i = 1; i < 255; i++) { String r = cs.take().get(); if (r != null) return r; }
            } finally { p.shutdownNow(); }
            throw new IOException("No encontré el WiiM. Revisá que esté encendido y en la misma red.");
        } }); }

        @JavascriptInterface public void ask(String id, final String prompt, final String jpg) { corre(nube, id, new Tarea() { public String run() throws Exception {
            JSONObject img = new JSONObject().put("type", "image").put("source", new JSONObject().put("type", "base64").put("media_type", "image/jpeg").put("data", jpg));
            JSONArray c = new JSONArray().put(img).put(new JSONObject().put("type", "text").put("text", prompt));
            JSONObject q = new JSONObject().put("model", "claude-haiku-5-5").put("max_tokens", 1500).put("messages", new JSONArray().put(new JSONObject().put("role", "user").put("content", c)));
            HttpURLConnection h = (HttpURLConnection) new URL("https://api.anthropic.com/v1/messages").openConnection(); h.setDoOutput(true); h.setConnectTimeout(10000);
            h.setRequestProperty("content-type", "application/json"); h.setRequestProperty("x-api-key", prefs.getString("claude", "")); h.setRequestProperty("anthropic-version", "2023-06-01");
            OutputStream o = h.getOutputStream(); o.write(q.toString().getBytes("UTF-8")); o.close();
            String r; try { r = Net.leer(h, 45000); } catch (IOException e) { String m = String.valueOf(e.getMessage()); throw new IOException(m.startsWith("HTTP 401") ? "La clave de Claude no es válida." : m.startsWith("HTTP") ? "Claude respondió con un error: " + m.substring(0, Math.min(180, m.length())) : m); }
            JSONArray k = new JSONObject(r).getJSONArray("content"); StringBuilder t = new StringBuilder(); for (int i = 0; i < k.length(); i++) t.append(k.getJSONObject(i).optString("text")); return t.toString();
        } }); }

        @JavascriptInterface public void listen(final String id) { runOnUiThread(new Runnable() { public void run() {
            final Runnable go = new Runnable() { public void run() { corre(nube, id, new Tarea() { public String run() throws Exception { return oir(); } }); } };
            if (tiene(Manifest.permission.RECORD_AUDIO)) go.run(); else { traMic = go; requestPermissions(new String[] { Manifest.permission.RECORD_AUDIO }, 2); }
        } }); }
    }

    /** Graba 9 segundos, los manda a AudD y borra el archivo. */
    String oir() throws Exception {
        if (!tiene(Manifest.permission.RECORD_AUDIO)) throw new IOException("Falta el permiso del micrófono.");
        File f = new File(getCacheDir(), "disco.m4a"); MediaRecorder r = new MediaRecorder();
        try {
            r.setAudioSource(MediaRecorder.AudioSource.MIC); r.setOutputFormat(MediaRecorder.OutputFormat.MPEG_4); r.setAudioEncoder(MediaRecorder.AudioEncoder.AAC);
            r.setAudioChannels(1); r.setAudioSamplingRate(44100); r.setAudioEncodingBitRate(128000); r.setOutputFile(f.getAbsolutePath()); r.prepare(); r.start(); Thread.sleep(9000); r.stop();
        } finally { r.release(); }
        try {
            byte[] b = new byte[(int) f.length()]; DataInputStream in = new DataInputStream(new FileInputStream(f)); try { in.readFully(b); } finally { in.close(); }
            return Net.audd("https://api.audd.io/", prefs.getString("audd", ""), b);
        } finally { f.delete(); }
    }
}
