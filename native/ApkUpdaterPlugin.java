package com.willchiou.qingyubiao;

import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;
import androidx.core.content.FileProvider;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * App 內更新：下載新版 APK 到快取資料夾，再叫出系統安裝畫面。
 * 錯誤代碼：NEED_PERMISSION（尚未允許安裝應用程式，已開啟設定頁）、BUSY、BAD_URL、DOWNLOAD。
 */
@CapacitorPlugin(name = "ApkUpdater")
public class ApkUpdaterPlugin extends Plugin {

    private static final String PREFIX = "https://github.com/WillChiou6529/qingyubiao/releases/download/";
    private final AtomicBoolean busy = new AtomicBoolean(false);

    @PluginMethod
    public void install(PluginCall call) {
        String url = call.getString("url");
        if (url == null || !url.startsWith(PREFIX) || !url.endsWith(".apk")) {
            call.reject("bad url", "BAD_URL");
            return;
        }
        // Android 8+：還沒允許「安裝不明應用程式」就先帶去設定頁，不浪費流量下載
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O
                && !getContext().getPackageManager().canRequestPackageInstalls()) {
            try {
                Intent s = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                        Uri.parse("package:" + getContext().getPackageName()));
                s.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                getContext().startActivity(s);
            } catch (Exception ignored) {
            }
            call.reject("need install permission", "NEED_PERMISSION");
            return;
        }
        if (!busy.compareAndSet(false, true)) {
            call.reject("already downloading", "BUSY");
            return;
        }
        new Thread(() -> {
            HttpURLConnection c = null;
            File part = null;
            try {
                File dir = new File(getContext().getCacheDir(), "update");
                if (!dir.exists() && !dir.mkdirs()) throw new IOException("cannot create cache dir");
                String name = url.substring(PREFIX.length()).replaceAll("[^A-Za-z0-9._-]", "_");
                File out = new File(dir, name);
                part = new File(dir, name + ".part");
                URL u = new URL(url);
                int code = 0;
                for (int i = 0; i < 8; i++) {   // GitHub 會轉址到下載伺服器，手動跟隨（只接受 https）
                    c = (HttpURLConnection) u.openConnection();
                    c.setInstanceFollowRedirects(false);
                    c.setConnectTimeout(15000);
                    c.setReadTimeout(30000);
                    code = c.getResponseCode();
                    if (code >= 300 && code < 400) {
                        String loc = c.getHeaderField("Location");
                        c.disconnect();
                        c = null;
                        if (loc == null) throw new IOException("redirect without location");
                        u = new URL(u, loc);
                        if (!"https".equals(u.getProtocol())) throw new IOException("insecure redirect");
                        continue;
                    }
                    break;
                }
                if (c == null || code != 200) throw new IOException("HTTP " + code);
                long total = c.getContentLengthLong();
                // 之前已完整下載過同一版就直接安裝
                if (!(total > 0 && out.exists() && out.length() == total)) {
                    long got = 0;
                    try (InputStream in = c.getInputStream(); OutputStream os = new FileOutputStream(part)) {
                        byte[] buf = new byte[65536];
                        int n, last = -1;
                        while ((n = in.read(buf)) > 0) {
                            os.write(buf, 0, n);
                            got += n;
                            if (total > 0) {
                                int pct = (int) (got * 100 / total);
                                if (pct != last) {
                                    last = pct;
                                    JSObject p = new JSObject();
                                    p.put("percent", pct);
                                    notifyListeners("progress", p);
                                }
                            }
                        }
                    }
                    if (total > 0 && got != total) throw new IOException("incomplete download " + got + "/" + total);
                    if (out.exists() && !out.delete()) throw new IOException("cannot replace old file");
                    if (!part.renameTo(out)) throw new IOException("cannot save file");
                }
                Uri uri = FileProvider.getUriForFile(getContext(), getContext().getPackageName() + ".fileprovider", out);
                Intent it = new Intent(Intent.ACTION_VIEW);
                it.setDataAndType(uri, "application/vnd.android.package-archive");
                it.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
                if (getActivity() != null) getActivity().runOnUiThread(() -> getActivity().startActivity(it));
                else getContext().startActivity(it);
                call.resolve();
            } catch (Throwable e) {
                if (part != null && part.exists()) part.delete();
                call.reject(e.toString(), "DOWNLOAD");
            } finally {
                if (c != null) c.disconnect();
                busy.set(false);
            }
        }).start();
    }
}
