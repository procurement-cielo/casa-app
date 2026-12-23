package casa.app;

import java.io.*;
import java.net.*;
import java.security.MessageDigest;
import java.util.*;

/**
 * Actualizaciones de la interfaz sin reinstalar. Sin dependencias de Android, para poder probarla aparte.
 * Baja version.json, comprueba cada archivo con su SHA-256 y solo entonces la deja lista.
 * Una versión nueva queda "a prueba" hasta que la página avisa que arrancó; si no avisa, se vuelve a la anterior.
 */
class Ota {
    final File dir; final String base; final int nativa, incluida; private final Properties e = new Properties();

    Ota(File dir, String base, int nativa, int incluida) {
        this.dir = dir; this.base = base; this.nativa = nativa; this.incluida = incluida; dir.mkdirs();
        try { InputStream i = new FileInputStream(new File(dir, "estado")); try { e.load(i); } finally { i.close(); } } catch (IOException x) { }
        if (n("prueba") > 0) revertir();                    // se cerró durante la prueba
        if (n("activa") <= incluida) { e.remove("activa"); guardar(); }   // el APK nuevo ya la trae
    }
    private int n(String k) { try { return Integer.parseInt(e.getProperty(k, "0")); } catch (NumberFormatException x) { return 0; } }
    private void guardar() { try { File t = new File(dir, "estado.tmp"); OutputStream o = new FileOutputStream(t); try { e.store(o, null); } finally { o.close(); } if (!t.renameTo(new File(dir, "estado"))) throw new IOException("estado"); } catch (IOException x) { } }

    synchronized int version() { return Math.max(n("activa"), incluida); }
    synchronized int lista() { int l = n("lista"); return l > version() && new File(dir, "v" + l).isDirectory() ? l : 0; }
    /** Archivo de la versión activa, o null para usar el que viene en el APK. */
    synchronized File archivo(String f) { int a = n("activa"); if (a <= incluida || !f.matches("[a-z0-9_-]+(\\.[a-z0-9]+)+")) return null; File x = new File(dir, "v" + a + "/" + f); return x.isFile() ? x : null; }

    synchronized boolean aplicar() { int l = lista(); if (l == 0) return false; e.setProperty("anterior", "" + n("activa")); e.setProperty("activa", "" + l); e.setProperty("prueba", "1"); e.remove("lista"); guardar(); return true; }
    synchronized void arranco() { if (n("prueba") == 0) return; e.remove("prueba"); guardar(); File[] d = dir.listFiles(); if (d != null) for (File x : d) if (x.isDirectory() && !x.getName().equals("v" + n("activa")) && !x.getName().equals("v" + n("anterior"))) borrar(x); }
    synchronized boolean revertir() { if (n("prueba") == 0) return false; e.setProperty("mala", "" + n("activa")); e.setProperty("activa", "" + n("anterior")); e.remove("prueba"); guardar(); return true; }

    /** Devuelve la versión nueva que quedó lista, o 0 si no hay. */
    int buscar() throws Exception {
        String[] lineas = new String(bajar("version.txt", 20000), "UTF-8").trim().split("\n"); int v = 0, min = 0; Map<String, String> fs = new LinkedHashMap<String, String>();
        for (String s : lineas) { String[] p = s.trim().split("\\s+"); if (p.length != 2) throw new IOException("version.txt no se entiende."); if (p[0].equals("version")) v = Integer.parseInt(p[1]); else if (p[0].equals("nativa")) min = Integer.parseInt(p[1]); else fs.put(p[0], p[1]); }
        synchronized (this) { if (v <= version() || v == n("mala")) return 0; if (lista() == v) return v; }
        if (min > nativa) throw new IOException("Hay una versión nueva, pero esa sí necesita instalarse a mano.");
        if (!fs.containsKey("index.html") || !fs.containsKey("app.js")) throw new IOException("La versión nueva está incompleta.");
        File t = new File(dir, "bajando"); borrar(t); t.mkdirs();
        for (Map.Entry<String, String> f : fs.entrySet()) {
            if (!f.getKey().matches("[a-z0-9_-]+(\\.[a-z0-9]+)+") || f.getKey().equals("privado.js")) throw new IOException("Nombre de archivo inválido.");
            byte[] b = bajar(f.getKey(), 6000000); if (!sha(b).equals(f.getValue())) throw new IOException("La descarga llegó incompleta. Se intenta de nuevo más tarde.");
            OutputStream o = new FileOutputStream(new File(t, f.getKey())); try { o.write(b); } finally { o.close(); }
        }
        synchronized (this) { File d = new File(dir, "v" + v); borrar(d); if (!t.renameTo(d)) throw new IOException("No hay espacio para la actualización."); e.setProperty("lista", "" + v); guardar(); }
        return v;
    }
    private byte[] bajar(String f, int max) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(base + f + "?t=" + System.currentTimeMillis() / 60000).openConnection(); c.setConnectTimeout(10000); c.setReadTimeout(20000); c.setUseCaches(false);
        try { if (c.getResponseCode() != 200) throw new IOException("No pude revisar actualizaciones (" + c.getResponseCode() + ").");
            InputStream i = c.getInputStream(); ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[8192]; int n; while ((n = i.read(b)) > 0) { o.write(b, 0, n); if (o.size() > max) throw new IOException("Archivo demasiado grande."); } return o.toByteArray();
        } finally { c.disconnect(); }
    }
    static String sha(byte[] b) throws Exception { StringBuilder s = new StringBuilder(); for (byte x : MessageDigest.getInstance("SHA-256").digest(b)) s.append(String.format("%02x", x)); return s.toString(); }
    static void borrar(File f) { File[] l = f.listFiles(); if (l != null) for (File x : l) borrar(x); f.delete(); }
}
