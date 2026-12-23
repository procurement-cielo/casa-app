package casa.celular;

import android.app.job.*;

/** Revisa la pared cada 15 minutos, lo más seguido que permite Android. */
public class Trabajo extends JobService {
    @Override public boolean onStartJob(final JobParameters p) { new Thread() { public void run() { boolean otra = false; try { Muro.trae(getApplicationContext()); } catch (java.io.IOException e) { otra = true; } catch (Exception e) { } jobFinished(p, otra); } }.start(); return true; }
    @Override public boolean onStopJob(JobParameters p) { return true; }
}
