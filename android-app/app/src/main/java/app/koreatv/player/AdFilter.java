package app.koreatv.player;

import java.util.Locale;

final class AdFilter {
    private static final String[] AD_DOMAINS = {
        "doubleclick.net", "googlesyndication.com", "googleadservices.com",
        "adservice.google.com", "googletagservices.com", "adnxs.com"
    };

    private static boolean belongsTo(String host, String domain) {
        return host.equals(domain) || host.endsWith("." + domain);
    }

    static boolean blocked(String host, String path) {
        if (host == null) return false;
        host = host.toLowerCase(Locale.ROOT);
        for (String domain : AD_DOMAINS) {
            if (belongsTo(host, domain)) return true;
        }
        if (path == null) return false;
        if (!belongsTo(host, "youtube.com") && !belongsTo(host, "youtube-nocookie.com")) return false;
        return path.equals("/api/stats/ads") || path.startsWith("/api/stats/ads/") ||
            path.equals("/pagead") || path.startsWith("/pagead/") ||
            path.startsWith("/get_midroll_info") || path.startsWith("/youtubei/v1/player/ad_break");
    }
}
