package app.koreatv.player;

import android.net.Uri;
import android.util.Log;
import android.webkit.WebResourceResponse;

import java.io.ByteArrayInputStream;
import java.io.FilterInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.SequenceInputStream;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.Collections;
import javax.net.ssl.HttpsURLConnection;

/** Older WebViews have no document-start callback inside a cross-origin iframe.
 * Run our local frame monitor alongside the public embed script, only in this WebView.
 * Never proxy the viewer's documents, API requests, credentials or media streams.
 */
final class LegacyEmbed {
    static boolean matches(Uri u) {
        if (!"https".equals(u.getScheme()) || u.getPort() != -1 || u.getUserInfo() != null ||
                u.getQuery() != null) return false;
        if (!"www.youtube.com".equals(u.getHost()) && !"www.youtube-nocookie.com".equals(u.getHost()))
            return false;
        String path = u.getEncodedPath();
        return path != null && path.matches("/s/player/[\\w-]+/player_embed[\\w.-]*/[\\w-]+/base\\.js");
    }

    static WebResourceResponse open(Uri uri, String script, String agent) {
        HttpsURLConnection conn = null;
        try {
            conn = (HttpsURLConnection) new URL(uri.toString()).openConnection();
            conn.setConnectTimeout(4500);
            conn.setReadTimeout(9000);
            conn.setInstanceFollowRedirects(false);
            conn.setRequestProperty("User-Agent", agent);
            conn.setRequestProperty("Accept-Encoding", "identity");
            if (conn.getResponseCode() != 200 || conn.getContentType() == null ||
                    !conn.getContentType().contains("javascript") || conn.getContentEncoding()!=null)
                return null;
            final HttpsURLConnection source = conn;
            InputStream original = new FilterInputStream(source.getInputStream()) {
                @Override public void close() throws IOException {
                    try { super.close(); } finally { source.disconnect(); }
                }
            };
            byte[] extra = ("\n;" + script + "\n").getBytes(StandardCharsets.UTF_8);
            WebResourceResponse response = new WebResourceResponse("application/javascript", "UTF-8",
                200, "OK", Collections.singletonMap("Cache-Control", "no-store"),
                new SequenceInputStream(original, new ByteArrayInputStream(extra)));
            conn = null; // The WebView now owns the response stream.
            return response;
        } catch (IOException e) {
            Log.w("KoreaTV", "Embed monitor unavailable " + e.getClass().getSimpleName());
            return null;
        } finally {
            if (conn != null) conn.disconnect();
        }
    }
}
