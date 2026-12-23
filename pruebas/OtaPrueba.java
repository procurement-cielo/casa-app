package casa.app;
import java.io.*; import java.nio.file.*;
/** Uso: java casa.app.OtaPrueba <carpeta servida> <url> */
class OtaPrueba {
    static void pub(String d, int v, int min, String js, boolean mal) throws Exception { Files.write(Paths.get(d, "index.html"), ("h" + v).getBytes()); Files.write(Paths.get(d, "app.js"), js.getBytes());
        Files.write(Paths.get(d, "version.txt"), ("version " + v + "\nnativa " + min + "\nindex.html " + Ota.sha(("h" + v).getBytes()) + "\napp.js " + (mal ? "00" : Ota.sha(js.getBytes())) + "\n").getBytes()); }
    static void es(String n, Object a, Object b) { System.out.println((a.equals(b) ? "bien " : "MAL  ") + n + " " + a); if (!a.equals(b)) System.exit(1); }
    static String err(Ota o) { try { return "" + o.buscar(); } catch (Exception e) { return "error"; } }
    public static void main(String[] x) throws Exception {
        String d = x[0], u = x[1]; File t = Files.createTempDirectory("ota").toFile();
        Ota o = new Ota(t, u, 2, 1); pub(d, 1, 2, "a", false); es("sin novedad", o.buscar(), 0); es("usa el APK", o.archivo("app.js") == null, true);
        pub(d, 2, 2, "b", true); es("dañada se rechaza", err(o), "error"); es("sigue en", o.version(), 1);
        pub(d, 2, 3, "b", false); es("exige APK nuevo", err(o), "error");
        pub(d, 2, 2, "b", false); es("baja", o.buscar(), 2); es("aplica", o.aplicar(), true); o.arranco(); es("activa", o.version(), 2); es("contenido", new String(Files.readAllBytes(o.archivo("app.js").toPath())), "b");
        o = new Ota(t, u, 2, 1); es("persiste", o.version(), 2);
        pub(d, 3, 2, "roto", false); o.buscar(); o.aplicar(); es("a prueba", o.version(), 3); es("no arrancó, vuelve", o.revertir(), true); es("quedó en", o.version(), 2); es("no repite la mala", o.buscar(), 0);
        pub(d, 4, 2, "c", false); o.buscar(); o.aplicar(); o = new Ota(t, u, 2, 1); es("se cerró a prueba, vuelve", o.version(), 2);
        pub(d, 5, 2, "d", false); o.buscar(); o.aplicar(); o.arranco(); es("la siguiente entra", o.version(), 5); es("ruta rara", o.archivo("../estado") == null, true);
        o = new Ota(t, u, 2, 6); es("APK más nuevo gana", o.version(), 6); es("sin archivos viejos", o.archivo("app.js") == null, true);
    }
}
