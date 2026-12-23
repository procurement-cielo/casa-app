package casa.celular;

import java.io.*;
import java.net.*;
import javax.crypto.Cipher;
import javax.crypto.spec.*;

/** Lee lo que hay en la pared. Llega cifrado; la llave está solo en este celular. Sin dependencias de Android, para probarlo aparte. */
class Datos {
    static final String BASE = "https://casa-7c25c-default-rtdb.firebaseio.com/casa/";
    static String baja(String canal) throws Exception {
        if (!canal.matches("casa-[0-9a-f]{32}")) throw new IOException("Canal inválido.");
        HttpURLConnection c = (HttpURLConnection) new URL(BASE + canal + "/e/l.json").openConnection(); c.setConnectTimeout(12000); c.setReadTimeout(15000);
        try { if (c.getResponseCode() != 200) throw new IOException("HTTP " + c.getResponseCode()); ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[8192]; int n; InputStream in = c.getInputStream(); while ((n = in.read(b)) > 0) o.write(b, 0, n); return new String(o.toByteArray(), "UTF-8").trim(); }
        finally { c.disconnect(); }
    }
    static String abre(byte[] u, byte[] llave) throws Exception {
        Cipher c = Cipher.getInstance("AES/GCM/NoPadding"); c.init(Cipher.DECRYPT_MODE, new SecretKeySpec(llave, "AES"), new GCMParameterSpec(128, u, 0, 12)); return new String(c.doFinal(u, 12, u.length - 12), "UTF-8");
    }
}
