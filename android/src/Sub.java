package casa.app;

import android.app.Activity;
import android.bluetooth.*;
import android.bluetooth.le.*;
import android.content.Intent;
import android.os.ParcelUuid;
import java.io.IOException;
import java.util.*;
import java.util.concurrent.*;
import org.json.*;

/** Tubería Bluetooth hacia el subwoofer SVS. Solo pasa mensajes: el idioma vive en web/app.js, para poder mejorarlo sin reinstalar. */
class Sub extends BluetoothGattCallback {
    static final UUID SERV = UUID.fromString("1fee6acf-a826-4e37-9635-4d8a01642c5d"), CAR = UUID.fromString("6409d79d-cd28-479c-a639-92f9e1948b43"), AVISOS = UUID.fromString("00002902-0000-1000-8000-00805f9b34fb");
    interface Oyente { void llega(String hex); void cae(); }
    private final Activity act; private final Oyente oye;
    private volatile BluetoothGatt g; private volatile BluetoothGattCharacteristic c; private volatile boolean lista; private volatile CountDownLatch espera; private volatile String error;
    Sub(Activity a, Oyente o) { act = a; oye = o; }

    private BluetoothAdapter radio() throws IOException {
        BluetoothAdapter a = BluetoothAdapter.getDefaultAdapter(); if (a == null) throw new IOException("Esta tablet no tiene Bluetooth.");
        if (!a.isEnabled()) { act.runOnUiThread(new Runnable() { public void run() { try { act.startActivity(new Intent(BluetoothAdapter.ACTION_REQUEST_ENABLE)); } catch (Exception e) { } } }); throw new IOException("Enciendan el Bluetooth de la tablet y prueben de nuevo."); }
        return a;
    }

    /** Lista los equipos cercanos: [{m: dirección, n: nombre, s: es SVS}] */
    String busca() throws Exception {
        BluetoothLeScanner e = radio().getBluetoothLeScanner(); if (e == null) throw new IOException("El Bluetooth no está listo. Prueben de nuevo.");
        final Map<String, JSONObject> v = new ConcurrentHashMap<String, JSONObject>(); final CountDownLatch ya = new CountDownLatch(1); final int[] falla = { 0 };
        ScanCallback k = new ScanCallback() {
            @Override public void onScanResult(int t, ScanResult r) { try {
                ScanRecord d = r.getScanRecord(); String n = d == null ? null : d.getDeviceName(); if (n == null) n = r.getDevice().getName(); boolean s = d != null && d.getServiceUuids() != null && d.getServiceUuids().contains(new ParcelUuid(SERV));
                String m = r.getDevice().getAddress(); JSONObject a = v.get(m); if (a != null) { s |= a.optBoolean("s"); if (n == null) n = a.optString("n"); } if (n == null) n = ""; if (!s && n.isEmpty()) return;
                v.put(m, new JSONObject().put("m", m).put("n", n).put("s", s)); if (s && !n.isEmpty()) ya.countDown();
            } catch (Exception x) { } }
            @Override public void onScanFailed(int c) { falla[0] = c; ya.countDown(); }
        };
        e.startScan(null, new ScanSettings.Builder().setScanMode(ScanSettings.SCAN_MODE_LOW_LATENCY).build(), k);
        try { ya.await(9, TimeUnit.SECONDS); } finally { try { e.stopScan(k); } catch (Exception x) { } }
        if (falla[0] != 0) throw new IOException("No se pudo buscar por Bluetooth (" + falla[0] + ").");
        return new JSONArray(v.values()).toString();
    }

    String abre(final String mac) throws Exception {
        if (!BluetoothAdapter.checkBluetoothAddress(mac)) throw new IOException("Dirección inválida.");
        if (lista && g != null && g.getDevice().getAddress().equals(mac)) return "ok";
        final BluetoothDevice d = radio().getRemoteDevice(mac); String fallo = null;
        for (int i = 0; i < 2; i++) {      // el primer intento de Android falla a veces sin motivo
            cierra(); error = null; final CountDownLatch l = espera = new CountDownLatch(1);
            act.runOnUiThread(new Runnable() { public void run() { try { g = d.connectGatt(act, false, Sub.this, BluetoothDevice.TRANSPORT_LE); } catch (Exception e) { listo("Falta el permiso de Bluetooth."); } } });
            l.await(12, TimeUnit.SECONDS); if (lista) return "ok"; fallo = error; Thread.sleep(400);
        }
        cierra(); throw new IOException(fallo != null ? fallo : "El subwoofer no contesta. Cierren la app de SVS en el celular y revisen que esté encendido.");
    }

    String manda(String hex) throws Exception {
        if (!hex.matches("aa([0-9a-f]{2}){6,60}")) throw new IOException("Mensaje inválido.");
        BluetoothGatt q = g; BluetoothGattCharacteristic k = c; if (!lista || q == null || k == null) throw new IOException("El subwoofer está desconectado.");
        byte[] b = new byte[hex.length() / 2]; for (int i = 0; i < b.length; i++) b[i] = (byte) Integer.parseInt(hex.substring(i * 2, i * 2 + 2), 16);
        error = null; CountDownLatch l = espera = new CountDownLatch(1); k.setValue(b);
        k.setWriteType((k.getProperties() & BluetoothGattCharacteristic.PROPERTY_WRITE) != 0 ? BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT : BluetoothGattCharacteristic.WRITE_TYPE_NO_RESPONSE);
        if (!q.writeCharacteristic(k)) throw new IOException("El subwoofer está ocupado.");
        if (!l.await(4, TimeUnit.SECONDS) || error != null) { cierra(); throw new IOException("El subwoofer dejó de contestar."); }
        return "ok";
    }

    void cierra() { lista = false; c = null; BluetoothGatt q = g; g = null; if (q != null) try { q.disconnect(); q.close(); } catch (Exception e) { } }
    private void listo(String e) { error = e; CountDownLatch l = espera; if (l != null) l.countDown(); }

    @Override public void onConnectionStateChange(BluetoothGatt q, int st, int s) {
        if (g != null && q != g) return;
        if (s == BluetoothProfile.STATE_CONNECTED && st == BluetoothGatt.GATT_SUCCESS) { if (!q.discoverServices()) listo("No se pudo hablar con el subwoofer."); }
        else if (s == BluetoothProfile.STATE_DISCONNECTED) { boolean antes = lista; cierra(); listo(antes ? "El subwoofer se desconectó." : null); if (antes) oye.cae(); }
    }
    @Override public void onServicesDiscovered(BluetoothGatt q, int st) {
        BluetoothGattService s = q.getService(SERV); BluetoothGattCharacteristic k = s == null ? null : s.getCharacteristic(CAR); if (k == null) { listo("Ese equipo no es un subwoofer SVS."); return; }
        c = k; q.setCharacteristicNotification(k, true); BluetoothGattDescriptor d = k.getDescriptor(AVISOS); if (d == null) { listo("Ese subwoofer no manda respuestas."); return; }
        d.setValue((k.getProperties() & BluetoothGattCharacteristic.PROPERTY_NOTIFY) != 0 ? BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE : BluetoothGattDescriptor.ENABLE_INDICATION_VALUE); if (!q.writeDescriptor(d)) listo("No se pudo hablar con el subwoofer.");
    }
    @Override public void onDescriptorWrite(BluetoothGatt q, BluetoothGattDescriptor d, int st) { if (st == BluetoothGatt.GATT_SUCCESS) { lista = true; listo(null); } else listo("El subwoofer rechazó la conexión."); }
    @Override public void onCharacteristicWrite(BluetoothGatt q, BluetoothGattCharacteristic k, int st) { listo(st == BluetoothGatt.GATT_SUCCESS ? null : "rechazado"); }
    @Override public void onCharacteristicChanged(BluetoothGatt q, BluetoothGattCharacteristic k) { byte[] b = k.getValue(); if (b == null) return; StringBuilder t = new StringBuilder(); for (byte x : b) t.append(String.format("%02x", x)); oye.llega(t.toString()); }
}
