package app.koreatv.player;

import android.net.Uri;
import android.util.Log;
import android.webkit.WebResourceResponse;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;
import org.json.JSONTokener;

import java.io.BufferedReader;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStreamReader;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import javax.net.ssl.HttpsURLConnection;

/** Resolve the current public live broadcast only for channels bundled with this app. */
final class LiveBroadcast {
    private static final String ENDPOINT = "https://mirogun2.github.io/koreatv/_live/";
    private static final Pattern PLAYER = Pattern.compile("ytInitialPlayerResponse\\s*=\\s*(?=\\{)");
    private final Map<String, String> pages = new HashMap<>();

    LiveBroadcast(String html) {
        String marker = "<script id=\"channels\" type=\"application/json\">";
        int index = html.indexOf(marker);
        if (index < 0) return;
        int end = html.indexOf("</script>", index);
        if (end < 0) return;
        try {
            JSONArray channels = new JSONArray(html.substring(index + marker.length(), end));
            for (int i = 0; i < channels.length(); i++) {
                JSONObject c = channels.getJSONObject(i);
                String page = c.optString("fallbackUrl");
                if ("youtube".equals(c.optString("type")) && "live".equals(c.optString("mode")) &&
                    page.matches("https://www\\.youtube\\.com/@[A-Za-z0-9_-]+/live")) {
                    pages.put(c.getString("channelId"), page);
                }
            }
        } catch (JSONException e) {
            Log.w("KoreaTV", "Live list unavailable");
        }
    }

    WebResourceResponse lookup(Uri uri) {
        String request = uri.toString();
        if (!request.startsWith(ENDPOINT)) return null;
        String channel = request.substring(ENDPOINT.length());
        String video = "";
        if (pages.containsKey(channel)) {
            try {
                video = current(pages.get(channel), channel);
            } catch (IOException | JSONException e) {
                Log.w("KoreaTV", "Live page unavailable " + e.getClass().getSimpleName());
            }
        }
        Log.i("KoreaTV", video.isEmpty() ? "No matching live broadcast" : "Verified live broadcast");
        return new WebResourceResponse("text/plain", "UTF-8", 200, "OK",
                Collections.singletonMap("Cache-Control", "no-store"),
                new ByteArrayInputStream(video.getBytes(StandardCharsets.UTF_8)));
    }

    private static String current(String url, String channel) throws IOException, JSONException {
        HttpsURLConnection conn = (HttpsURLConnection) new URL(url).openConnection();
        conn.setConnectTimeout(5000);
        conn.setReadTimeout(6500);
        conn.setInstanceFollowRedirects(false);
        conn.setRequestProperty("Accept-Language", "ko-KR,ko;q=0.9");
        conn.setRequestProperty("User-Agent", "KoreaTV/2.0");
        try {
            if (conn.getResponseCode() != 200) return "";
            try (BufferedReader in = new BufferedReader(new InputStreamReader(
                    conn.getInputStream(), StandardCharsets.UTF_8))) {
                char[] buffer = new char[16384];
                StringBuilder html = new StringBuilder();
                for (int n; html.length() < 3000000 && (n = in.read(buffer)) != -1;) {
                    html.append(buffer, 0, n);
                }
                Matcher marker = PLAYER.matcher(html);
                if (!marker.find()) return "";
                JSONObject response = (JSONObject)new JSONTokener(html.substring(marker.end())).nextValue();
                JSONObject details = response.getJSONObject("videoDetails");
                JSONObject status = response.getJSONObject("playabilityStatus");
                String id = details.optString("videoId");
                if (channel.equals(details.optString("channelId")) && details.optBoolean("isLive") &&
                    "OK".equals(status.optString("status")) && status.optBoolean("playableInEmbed") &&
                    id.matches("[A-Za-z0-9_-]{11}")) return id;
                return "";
            }
        } finally {
            conn.disconnect();
        }
    }
}
