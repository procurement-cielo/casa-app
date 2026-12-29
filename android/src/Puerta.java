package casa.app;

import android.app.Notification;
import android.content.*;
import android.os.*;
import android.service.notification.*;
import java.util.*;
import org.json.*;

/** Avisos del llavín (EZVIZ) y de la alarma (Tapo). Android entrega aquí todas las notificaciones; solo se miran las de esas dos apps y las demás se descartan sin leerlas. */
public class Puerta extends NotificationListenerService {
    static final ArrayDeque<String> cola = new ArrayDeque<String>();
    static final LinkedHashMap<String, Long> vistos = new LinkedHashMap<String, Long>();
    static volatile Runnable avisa;

    static String de(String p) { return p == null ? null : p.toLowerCase(Locale.ROOT).contains("ezviz") ? "ezviz" : p.equals("com.tplink.iot") ? "tapo" : null; }
    static Intent app(Context c) { for (android.content.pm.PackageInfo p : c.getPackageManager().getInstalledPackages(0)) if ("ezviz".equals(de(p.packageName))) { Intent i = c.getPackageManager().getLaunchIntentForPackage(p.packageName); if (i != null) return i; } return null; }
    static String saca() { synchronized (cola) { JSONArray a = new JSONArray(); for (String x : cola) try { a.put(new JSONObject(x)); } catch (JSONException e) { } cola.clear(); return a.toString(); } }

    @Override public void onNotificationPosted(StatusBarNotification s) {
        String de = s == null ? null : de(s.getPackageName()); if (de == null) return;
        Notification n = s.getNotification(); if (n == null || n.extras == null || (n.flags & (Notification.FLAG_ONGOING_EVENT | Notification.FLAG_GROUP_SUMMARY)) != 0) return;
        String t = txt(n.extras, Notification.EXTRA_TITLE), c = txt(n.extras, Notification.EXTRA_BIG_TEXT); if (c.isEmpty()) c = txt(n.extras, Notification.EXTRA_TEXT); if ((t + c).isEmpty()) return;
        long h = s.getPostTime(); String k = s.getKey() + "|" + t + "|" + c;
        synchronized (cola) {
            Long u = vistos.get(k); if (u != null && h - u < 20000) return; vistos.put(k, h); while (vistos.size() > 40) vistos.remove(vistos.keySet().iterator().next());
            try { cola.add(new JSONObject().put("t", h).put("a", de).put("ti", t).put("tx", c).toString()); } catch (JSONException e) { } while (cola.size() > 20) cola.poll();
        }
        Runnable r = avisa; if (r != null) new Handler(Looper.getMainLooper()).post(r);
    }
    static String txt(Bundle b, String k) { CharSequence c = b.getCharSequence(k); String s = c == null ? "" : c.toString().trim(); return s.length() > 300 ? s.substring(0, 300) : s; }

    static boolean permiso(Context c) { String l = android.provider.Settings.Secure.getString(c.getContentResolver(), "enabled_notification_listeners"); return l != null && Arrays.asList(l.split(":")).contains(new ComponentName(c, Puerta.class).flattenToString()); }
    /** Después de instalar una versión nueva, Android a veces suelta el servicio: se le pide que lo vuelva a tomar. */
    static void retoma(Context c) { if (Build.VERSION.SDK_INT >= 24 && permiso(c)) try { NotificationListenerService.class.getMethod("requestRebind", ComponentName.class).invoke(null, new ComponentName(c, Puerta.class)); } catch (Exception e) { } }
}
