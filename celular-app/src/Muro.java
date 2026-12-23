package casa.celular;

import android.app.*;
import android.app.job.*;
import android.appwidget.*;
import android.content.*;
import android.graphics.*;
import android.os.Build;
import android.util.Base64;
import android.view.View;
import android.widget.RemoteViews;
import java.text.SimpleDateFormat;
import java.util.*;
import org.json.*;

/** El widget: la última notita de la pared y dos botones para contestar. */
public class Muro extends AppWidgetProvider {
    @Override public void onUpdate(final Context x, AppWidgetManager m, int[] ids) {
        pinta(x); programa(x); final PendingResult r = goAsync(); new Thread() { public void run() { try { trae(x); } catch (Exception e) { } finally { r.finish(); } } }.start();
    }
    static SharedPreferences p(Context x) { return x.getSharedPreferences("casa", Context.MODE_PRIVATE); }
    static void programa(Context x) {
        ((JobScheduler) x.getSystemService(Context.JOB_SCHEDULER_SERVICE)).schedule(new JobInfo.Builder(1, new ComponentName(x, Trabajo.class)).setPeriodic(15 * 60000L).setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY).setPersisted(true).build());
    }
    /** Baja lo que hay en la pared, repinta y avisa si hay algo nuevo de la otra persona. */
    static synchronized void trae(Context x) throws Exception {
        SharedPreferences s = p(x); String par = s.getString("par", ""); if (par.isEmpty()) return;
        JSONObject o = new JSONObject(new String(Base64.decode(par, Base64.URL_SAFE), "UTF-8")); String l = Datos.baja(o.getString("c")); if (l.equals("null") || l.length() < 20) return;
        JSONArray a = new JSONArray(Datos.abre(Base64.decode(l.substring(1, l.length() - 1).replace("\\/", "/"), Base64.DEFAULT), Base64.decode(o.getString("k"), Base64.DEFAULT)));
        JSONObject n = a.length() > 0 ? a.getJSONObject(0) : null; String id = n == null ? "" : n.optString("id"), antes = s.getString("id", null); s.edit().putString("ultima", n == null ? "" : n.toString()).putString("id", id).apply(); pinta(x);
        if (n != null && antes != null && !id.equals(antes) && !n.optString("de").equals(s.getString("yo", "")) && n.optLong("t") > s.getLong("visto", 0)) avisa(x, n);
    }
    static PendingIntent abre(Context x, Class<?> c, String modo, int k) { return PendingIntent.getActivity(x, k, new Intent(x, c).putExtra("modo", modo).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK), PendingIntent.FLAG_UPDATE_CURRENT | 0x04000000); }
    static Bitmap dibujo(JSONObject n) { String i = n.optString("img", ""); if (!i.startsWith("data:image/png;base64,")) return null; byte[] b = Base64.decode(i.substring(22), Base64.DEFAULT); return BitmapFactory.decodeByteArray(b, 0, b.length); }
    static void pinta(Context x) {
        SharedPreferences s = p(x); RemoteViews v = new RemoteViews(x.getPackageName(), R.layout.muro); boolean par = !s.getString("par", "").isEmpty(); String t = par ? "Todavía no hay notitas." : "Toquen aquí para conectar este celular.", q = ""; Bitmap b = null;
        try { String u = s.getString("ultima", ""); if (par && !u.isEmpty()) { JSONObject n = new JSONObject(u); b = dibujo(n); t = n.optString("txt", ""); Date d = new Date(n.optLong("t")); boolean hoy = new SimpleDateFormat("yyMMdd", Locale.US).format(d).equals(new SimpleDateFormat("yyMMdd", Locale.US).format(new Date())); q = n.optString("de") + ", " + new SimpleDateFormat(hoy ? "h:mm a" : "EEE d MMM, h:mm a", new Locale("es", "CR")).format(d); } } catch (Exception e) { }
        v.setViewVisibility(R.id.dibujo, b == null ? View.GONE : View.VISIBLE); v.setViewVisibility(R.id.texto, b == null ? View.VISIBLE : View.GONE); if (b != null) v.setImageViewBitmap(R.id.dibujo, b); v.setTextViewText(R.id.texto, t); v.setTextViewText(R.id.quien, q);
        v.setOnClickPendingIntent(R.id.nota, abre(x, Main.class, "", 1)); v.setOnClickPendingIntent(R.id.quien, abre(x, Main.class, "", 1)); v.setOnClickPendingIntent(R.id.escribir, abre(x, par ? Rapida.class : Main.class, "t", 2)); v.setOnClickPendingIntent(R.id.dibujar, abre(x, par ? Rapida.class : Main.class, "d", 3));
        AppWidgetManager.getInstance(x).updateAppWidget(new ComponentName(x, Muro.class), v);
    }
    static void avisa(Context x, JSONObject n) throws Exception {
        NotificationManager m = (NotificationManager) x.getSystemService(Context.NOTIFICATION_SERVICE); Notification.Builder b = new Notification.Builder(x); canal(x, b); Bitmap d = dibujo(n);
        b.setSmallIcon(android.R.drawable.ic_menu_edit).setColor(0xffd4ac62).setContentTitle("Notita de " + n.optString("de")).setContentText(d == null ? n.optString("txt") : "Un dibujo").setAutoCancel(true).setContentIntent(abre(x, Main.class, "", 1)); if (d != null) b.setLargeIcon(d); m.notify(1, b.build());
    }
    /** Los canales existen desde Android 8; se llaman por nombre porque se compila con herramientas anteriores. */
    static void canal(Context x, Notification.Builder b) {
        if (Build.VERSION.SDK_INT < 26) return; try { Class<?> c = Class.forName("android.app.NotificationChannel"); Object k = c.getConstructor(String.class, CharSequence.class, int.class).newInstance("notas", "Notitas", 3); NotificationManager.class.getMethod("createNotificationChannel", c).invoke(x.getSystemService(Context.NOTIFICATION_SERVICE), k); if (b != null) Notification.Builder.class.getMethod("setChannelId", String.class).invoke(b, "notas"); } catch (Exception e) { }
    }
}
