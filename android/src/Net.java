package casa.app;

import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.security.cert.X509Certificate;
import javax.net.ssl.*;

/** Red, sin dependencias de Android para poder probarla aparte. */
class Net {
    private static SSLSocketFactory local;

    static boolean privada(String ip) {
        if (ip == null || !ip.matches("\\d{1,3}(\\.\\d{1,3}){3}")) return false;
        String[] p = ip.split("\\."); int a = Integer.parseInt(p[0]), b = Integer.parseInt(p[1]);
        for (String x : p) if (Integer.parseInt(x) > 255) return false;
        return a == 10 || (a == 192 && b == 168) || (a == 172 && b >= 16 && b <= 31);
    }

    /** El WiiM usa un certificado autofirmado. Se acepta SOLO para IPs privadas de la casa. */
    private static synchronized SSLSocketFactory local() throws Exception {
        if (local == null) {
            TrustManager[] t = { new X509TrustManager() {
                public void checkClientTrusted(X509Certificate[] c, String a) {}
                public void checkServerTrusted(X509Certificate[] c, String a) {}
                public X509Certificate[] getAcceptedIssuers() { return new X509Certificate[0]; } } };
            SSLContext s = SSLContext.getInstance("TLS"); s.init(null, t, new SecureRandom()); local = s.getSocketFactory();
        }
        return local;
    }

    static String wiim(String ip, String cmd, int ms) throws Exception {
        if (!privada(ip)) throw new IOException("Dirección del WiiM inválida.");
        return wiimEn(ip, cmd, ms);
    }

    static String wiimEn(String host, String cmd, int ms) throws Exception {
        HttpsURLConnection c = (HttpsURLConnection) new URL("https://" + host + "/httpapi.asp?command=" + URLEncoder.encode(cmd, "UTF-8").replace("%3A", ":")).openConnection(Proxy.NO_PROXY);
        c.setSSLSocketFactory(local());
        c.setHostnameVerifier(new HostnameVerifier() { public boolean verify(String h, SSLSession s) { return true; } });
        return leer(c, ms);
    }

    static String leer(HttpURLConnection c, int ms) throws Exception {
        c.setConnectTimeout(ms); c.setReadTimeout(Math.max(ms, 3000));
        try {
            int code = c.getResponseCode(); InputStream in = code < 400 ? c.getInputStream() : c.getErrorStream();
            ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[8192]; int n;
            if (in != null) while ((n = in.read(b)) > 0) o.write(b, 0, n);
            String s = new String(o.toByteArray(), StandardCharsets.UTF_8);
            if (code >= 400) throw new IOException("HTTP " + code + ": " + s);
            return s;
        } finally { c.disconnect(); }
    }

    static String audd(String url, String token, byte[] audio) throws Exception {
        String lim = "----casa" + System.nanoTime();
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setDoOutput(true); c.setConnectTimeout(10000); c.setRequestProperty("Content-Type", "multipart/form-data; boundary=" + lim);
        OutputStream o = c.getOutputStream();
        String[][] f = { { "api_token", token }, { "return", "apple_music,spotify" } };
        for (String[] x : f) o.write(("--" + lim + "\r\nContent-Disposition: form-data; name=\"" + x[0] + "\"\r\n\r\n" + x[1] + "\r\n").getBytes("UTF-8"));
        o.write(("--" + lim + "\r\nContent-Disposition: form-data; name=\"file\"; filename=\"disco.m4a\"\r\nContent-Type: audio/mp4\r\n\r\n").getBytes("UTF-8"));
        o.write(audio); o.write(("\r\n--" + lim + "--\r\n").getBytes("UTF-8")); o.close();
        return leer(c, 25000);
    }
}
