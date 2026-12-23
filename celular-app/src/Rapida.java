package casa.celular;

import android.os.Bundle;
import android.view.*;

/** Ventanita que se abre desde el widget, para escribir o dibujar sin entrar a la app. */
public class Rapida extends Main {
    @Override boolean rapida() { return true; }
    @Override public void onCreate(Bundle b) { super.onCreate(b); float d = getResources().getDisplayMetrics().density; int a = getResources().getDisplayMetrics().widthPixels; getWindow().setLayout(Math.min((int) (a * .94f), (int) (560 * d)), (int) ("d".equals(modo) ? Math.min(a * .94f, 560 * d) * .5625f + 250 * d : 370 * d)); getWindow().setGravity(Gravity.CENTER); }
}
