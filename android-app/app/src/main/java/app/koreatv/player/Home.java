package app.koreatv.player;

import android.app.Activity;
import android.os.Bundle;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.net.Uri;
import android.view.Gravity;
import android.view.View;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;

/** A reversible two-app launcher. The stock home screen and its data stay intact. */
public final class Home extends Activity {
    private static final String NETFLIX = "com.netflix.mediaclient";

    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        LinearLayout panels = new LinearLayout(this);
        panels.setOrientation(LinearLayout.HORIZONTAL);
        panels.setBackgroundColor(Color.BLACK);
        setContentView(panels);
        panels.addView(panel("한국 TV", getDrawable(R.drawable.television), 0xff1449a9, 0xff082963,
                v -> startActivity(new Intent(this, Player.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))));
        Drawable logo;
        try {
            logo = getPackageManager().getApplicationIcon(NETFLIX);
        } catch (PackageManager.NameNotFoundException e) {
            logo = getDrawable(android.R.drawable.ic_media_play);
        }
        panels.addView(panel("넷플릭스", logo, 0xff242126, 0xff09090d, v -> launchNetflix()));
    }

    private int dp(int n) {
        return Math.round(n * getResources().getDisplayMetrics().density);
    }

    private LinearLayout panel(String name, Drawable icon, int top, int bottom, View.OnClickListener click) {
        LinearLayout box = new LinearLayout(this);
        box.setLayoutParams(new LinearLayout.LayoutParams(0, -1, 1));
        box.setGravity(Gravity.CENTER);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setContentDescription(name);
        GradientDrawable background = new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,
                new int[]{top, bottom});
        box.setBackground(new RippleDrawable(ColorStateList.valueOf(0x55ffffff), background, null));
        ImageView image = new ImageView(this);
        image.setImageDrawable(icon);
        image.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        box.addView(image, new LinearLayout.LayoutParams(dp(144), dp(144)));
        TextView label = new TextView(this);
        label.setTypeface(Typeface.DEFAULT_BOLD);
        label.setTextSize(52);
        label.setTextColor(Color.WHITE);
        label.setText(name);
        label.setGravity(Gravity.CENTER);
        label.setPadding(0, dp(16), 0, 0);
        label.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        box.addView(label);
        box.setFocusable(true);
        box.setOnClickListener(click);
        return box;
    }

    private void launchNetflix() {
        Intent app = getPackageManager().getLaunchIntentForPackage(NETFLIX);
        if (app == null) app = new Intent(Intent.ACTION_VIEW, Uri.parse("market://details?id=" + NETFLIX));
        try { startActivity(app.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); }
        catch (android.content.ActivityNotFoundException e) {
            Toast.makeText(this, "넷플릭스 앱을 확인해 주세요.", Toast.LENGTH_LONG).show();
        }
    }

    @Override public void onWindowFocusChanged(boolean focused) {
        super.onWindowFocusChanged(focused);
        if (focused) getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_LAYOUT_STABLE |
            View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN);
    }

    @Override public void onBackPressed() { /* This is the home screen. */ }
}
