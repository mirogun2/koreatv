package app.koreatv.player;

import android.app.Activity;
import android.content.Intent;
import android.content.ActivityNotFoundException;
import android.util.Log;
import androidx.webkit.WebViewCompat;
import androidx.webkit.WebViewFeature;
import java.io.ByteArrayInputStream;
import java.util.Collections;
import java.util.HashSet;
import java.util.Arrays;
import android.os.Bundle;
import android.graphics.Color;
import android.net.Uri;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.webkit.*;
import android.widget.FrameLayout;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;

public final class Player extends Activity {
    private static final String PAGE = "https://mirogun2.github.io/koreatv/koreatv.html";
    private static final int IMMERSIVE = View.SYSTEM_UI_FLAG_FULLSCREEN |
            View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY |
            View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN |
            View.SYSTEM_UI_FLAG_LAYOUT_STABLE;
    private FrameLayout root;
    private WebView browser;
    private View fullscreen;
    private WebChromeClient.CustomViewCallback done;
    private boolean usedAsset;
    private long pausedAt;

    private String readAsset(String name) {
        try (InputStream source=getAssets().open(name); ByteArrayOutputStream out=new ByteArrayOutputStream()) {
            byte[] buf=new byte[16384]; int n;
            while((n=source.read(buf))!=-1)out.write(buf,0,n);
            return new String(out.toByteArray(),StandardCharsets.UTF_8);
        } catch(java.io.IOException e) {
            throw new IllegalStateException("Missing asset " + name, e);
        }
    }

    private void bars() { getWindow().getDecorView().setSystemUiVisibility(IMMERSIVE); }

    @Override public void onWindowFocusChanged(boolean focus) {
        super.onWindowFocusChanged(focus);
        if (focus) bars();
    }
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        bars();
        root = new FrameLayout(this);
        root.setBackgroundColor(Color.BLACK);
        setContentView(root);
        browser = new WebView(this);
        root.addView(browser, new FrameLayout.LayoutParams(-1,-1));
        browser.setBackgroundColor(Color.BLACK);
        browser.setVerticalScrollBarEnabled(false);
        browser.setHorizontalScrollBarEnabled(false);
        browser.setOverScrollMode(View.OVER_SCROLL_NEVER);
        WebSettings s = browser.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setSupportMultipleWindows(false);
        s.setJavaScriptCanOpenWindowsAutomatically(false);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        s.setUseWideViewPort(true);
        s.setTextZoom(100);
        s.setSupportZoom(false);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        CookieManager cookies=CookieManager.getInstance();
        cookies.setAcceptCookie(true);
        cookies.setAcceptThirdPartyCookies(browser, true);
        final String ads=readAsset("ads.js");
        final LiveBroadcast live=new LiveBroadcast(readAsset("koreatv.html"));
        final String agent=s.getUserAgentString();
        final boolean docStart=WebViewFeature.isFeatureSupported(WebViewFeature.DOCUMENT_START_SCRIPT);
        Log.i("KoreaTV","Document-start support: "+docStart);
        if (docStart) {
            WebViewCompat.addDocumentStartJavaScript(browser, ads, new HashSet<>(Arrays.asList(
                "https://www.youtube.com","https://www.youtube-nocookie.com")));
        }
        browser.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest req) {
                Uri u=req.getUrl();
                if(!req.isForMainFrame() && "mirogun2.github.io".equals(u.getHost()) && "GET".equals(req.getMethod())) {
                    WebResourceResponse current=live.lookup(u);
                    if(current!=null)return current;
                }
                if(AdFilter.blocked(u.getHost(),u.getPath())) {
                    Log.d("KoreaTV","Ad request blocked");
                    return new WebResourceResponse("text/plain","UTF-8",204,"No Content",
                        Collections.singletonMap("Cache-Control","no-store"),new ByteArrayInputStream(new byte[0]));
                }
                if(!docStart && !req.isForMainFrame() && "GET".equals(req.getMethod()) && LegacyEmbed.matches(u))
                    return LegacyEmbed.open(u,ads,agent);
                return null;
            }

            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest req) {
                Uri u = req.getUrl();
                if (!"https".equals(u.getScheme())) return true;
                if (!req.isForMainFrame()) return false;
                if(req.hasGesture() && "www.youtube.com".equals(u.getHost())) {
                    try { startActivity(new Intent(Intent.ACTION_VIEW,u).addCategory(Intent.CATEGORY_BROWSABLE)); }
                    catch(ActivityNotFoundException e) { Log.w("KoreaTV","No external browser"); }
                    return true;
                }
                return !"mirogun2.github.io".equals(u.getHost()) ||
                       !"/koreatv/koreatv.html".equals(u.getPath());
            }
            @Override public void onReceivedError(WebView v, WebResourceRequest req, WebResourceError err) {
                if (req.isForMainFrame()) fallback();
            }
            @Override public void onReceivedHttpError(WebView v, WebResourceRequest req, WebResourceResponse resp) {
                if (req.isForMainFrame() && resp.getStatusCode() >= 400) fallback();
            }
            @Override public void onPageFinished(WebView v, String url) {
                if (!url.startsWith(PAGE)) return;
                if (!usedAsset) v.evaluateJavascript("!!document.querySelector('#channels') && window.koreaTVVersion>=8",
                    ready->{if(!"true".equals(ready))fallback();});
                v.evaluateJavascript(ads,null);
                v.evaluateJavascript("(function(){if(window.ktvReport)return;window.ktvReport=true;"+
                    "var last='';setInterval(function(){var v=document.querySelector('#media video'),"+
                    "p=window.YT&&YT.get&&YT.get('youtube-player'),a=document.getElementById('air');"+
                    "var kind=v?'tv':p?'youtube':'frame';var t=v?v.currentTime:(p&&p.getCurrentTime?p.getCurrentTime():0);"+
                    "var line='KTV: '+kind+' '+(a?a.textContent:'')+' t='+Math.floor(t||0);"+
                    "if(last!==line){console.info(line);last=line}},3000)})();",null);
            }
        });
        browser.setWebChromeClient(new WebChromeClient(){
            @Override public boolean onConsoleMessage(ConsoleMessage m) {
                String text=m.message();
                if(text.startsWith("KTV: ") && text.length()<90) Log.i("KoreaTV",text);
                else if(m.messageLevel()==ConsoleMessage.MessageLevel.ERROR)
                    Log.w("KoreaTV","JS error line "+m.lineNumber()+" type "+
                        (text.contains("SyntaxError")?"syntax":text.contains("TypeError")?"type":"other"));
                return true;
            }
            @Override public void onShowCustomView(View view, CustomViewCallback cb){
                if(fullscreen!=null){cb.onCustomViewHidden();return;}
                done=cb; fullscreen=view;
                root.addView(view,new FrameLayout.LayoutParams(-1,-1));
                bars();
            }
            @Override public void onHideCustomView(){closeFullscreen();}
        });
        refresh();
    }
    private void refresh(){
        usedAsset=false;
        browser.loadUrl(PAGE+"?v="+(System.currentTimeMillis()/3600000L)+"&app=2.2.1");
    }
    private void fallback(){
        if(usedAsset || isFinishing())return;
        usedAsset=true;
        String html=readAsset("koreatv.html");
        browser.post(()->{
            if(!isFinishing() && browser!=null)
                browser.loadDataWithBaseURL(PAGE+"?app=2.2.1",html,"text/html","utf-8",PAGE);
        });
    }
    private void closeFullscreen(){
        if(fullscreen==null)return;
        root.removeView(fullscreen);
        fullscreen=null;
        WebChromeClient.CustomViewCallback callback=done;done=null;
        if(callback!=null)callback.onCustomViewHidden();
        bars();
    }
    @Override public void onBackPressed(){
        if(fullscreen!=null){closeFullscreen();return;}
        browser.evaluateJavascript("(function(){var x=document.querySelector('#tv.wide');"+
          "if(!x)return false;document.getElementById('expand').click();return true;})();",
          result->{if(!"true".equals(result))finish();});
    }
    @Override public void onPause(){
        if(browser!=null){
            browser.evaluateJavascript("document.querySelectorAll('video').forEach(function(v){v.pause()});",null);
            browser.onPause();
            pausedAt=System.currentTimeMillis();
        }
        super.onPause();
    }
    @Override public void onResume(){
        super.onResume();bars();
        if(browser!=null){
            browser.onResume();
            if(pausedAt>0)refresh();
        }
    }
    @Override public void onDestroy(){
        closeFullscreen();
        if(browser!=null){
            root.removeView(browser);
            browser.stopLoading();
            browser.destroy();
            browser=null;
        }
        super.onDestroy();
    }
}
