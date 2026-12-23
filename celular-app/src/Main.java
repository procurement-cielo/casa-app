package casa.celular;

import android.app.Activity;
import android.content.*;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.view.*;
import android.webkit.*;
import android.widget.Toast;

/** La misma página del celular, adentro de una app, para que pueda tener widget y avisos. */
public class Main extends Activity {
    static final String ANFI = "procurement.cielorotocr.com", RUTA = "/casa-app/celular/";
    WebView w; volatile String modo = "";
    boolean rapida() { return false; }

    @Override public void onCreate(Bundle b) {
        super.onCreate(b); w = new WebView(this); w.setBackgroundColor(Color.rgb(11, 10, 8)); WebSettings s = w.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setTextZoom(100); s.setAllowFileAccess(false); s.setAllowContentAccess(false);
        w.addJavascriptInterface(new Puente(), "CasaApp");
        w.setWebViewClient(new WebViewClient() { @Override public boolean shouldOverrideUrlLoading(WebView v, String u) { Uri x = Uri.parse(u); return !("https".equals(x.getScheme()) && ANFI.equals(x.getHost()) && String.valueOf(x.getPath()).startsWith(RUTA)); } });
        setContentView(w); if (!rapida()) { getWindow().setStatusBarColor(0xff0b0a08); getWindow().setNavigationBarColor(0xff0b0a08); Muro.canal(this, null); Muro.programa(this); } abre(getIntent());
    }
    @Override protected void onNewIntent(Intent i) { super.onNewIntent(i); setIntent(i); abre(i); }
    void abre(Intent i) {
        Uri d = i.getData(); modo = i.getStringExtra("modo") == null ? "" : i.getStringExtra("modo");
        if (d != null && "casa-celular".equals(d.getScheme()) && d.getFragment() != null && d.getFragment().matches("[A-Za-z0-9_-]{60,600}")) { Muro.p(this).edit().putString("par", d.getFragment()).remove("ultima").remove("id").apply(); i.setData(null); }
        String par = Muro.p(this).getString("par", ""); w.loadUrl("about:blank"); w.loadUrl("https://" + ANFI + RUTA + (rapida() ? "?r=" + modo : "") + (par.isEmpty() ? "" : "#" + par)); w.requestFocus();
        Muro.p(this).edit().putLong("visto", System.currentTimeMillis()).apply();
    }
    void repinta() { final Context x = getApplicationContext(); new Thread() { public void run() { try { Muro.trae(x); } catch (Exception e) { } } }.start(); }
    @Override protected void onResume() { super.onResume(); w.onResume(); }
    @Override protected void onPause() { super.onPause(); w.onPause(); Muro.p(this).edit().putLong("visto", System.currentTimeMillis()).apply(); repinta(); }
    @Override protected void onDestroy() { w.destroy(); super.onDestroy(); }

    class Puente {
        @JavascriptInterface public void yo(String n) { if (n != null && n.length() < 40) Muro.p(Main.this).edit().putString("yo", n).apply(); }
        @JavascriptInterface public void cambio() { repinta(); }
        @JavascriptInterface public void teclado() { runOnUiThread(new Runnable() { public void run() { w.requestFocus(); ((android.view.inputmethod.InputMethodManager) getSystemService(INPUT_METHOD_SERVICE)).showSoftInput(w, 0); } }); }
        @JavascriptInterface public void listo() { runOnUiThread(new Runnable() { public void run() { if (!rapida()) return; Toast.makeText(getApplicationContext(), "Enviada a la pared", Toast.LENGTH_SHORT).show(); finish(); } }); }
    }
}
