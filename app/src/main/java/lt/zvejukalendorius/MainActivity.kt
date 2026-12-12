package lt.zvejukalendorius

import android.annotation.SuppressLint
import android.Manifest
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.content.Intent
import android.net.Uri
import android.webkit.JavascriptInterface
import android.webkit.WebChromeClient
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.ui.Modifier
import androidx.compose.ui.viewinterop.AndroidView
import androidx.webkit.WebViewAssetLoader

class MainActivity : ComponentActivity() {
    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            AndroidView(
                modifier = Modifier.fillMaxSize(),
                factory = { context ->
                    val assetLoader = WebViewAssetLoader.Builder()
                        .addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(context))
                        .build()
                    WebView(context).apply {
                        settings.javaScriptEnabled = true
                        settings.domStorageEnabled = true
                        settings.allowFileAccess = false
                        settings.allowContentAccess = false
                        settings.setSupportZoom(false)
                        webViewClient = object : WebViewClient() {
                            override fun shouldInterceptRequest(view: WebView, url: String) =
                                assetLoader.shouldInterceptRequest(Uri.parse(url))

                            override fun shouldOverrideUrlLoading(view: WebView, request: android.webkit.WebResourceRequest): Boolean {
                                val uri = request.url
                                return if (uri.scheme == "https" || uri.scheme == "http") {
                                    context.startActivity(Intent(Intent.ACTION_VIEW, uri))
                                    true
                                } else false
                            }
                        }
                        webChromeClient = WebChromeClient()
                        // Expose the truly installed versionName (e.g. 1.0.27)
                        // so the „Apie" tab can show it. In a plain browser
                        // this interface is absent and the page keeps its
                        // fallback „1.0".
                        addJavascriptInterface(object {
                            @JavascriptInterface
                            fun getVersionName(): String = try {
                                context.packageManager
                                    .getPackageInfo(context.packageName, 0)
                                    .versionName ?: "1.0"
                            } catch (e: Exception) {
                                "1.0"
                            }
                            @JavascriptInterface
                            fun syncReminders(json: String) {
                                ReminderScheduler.saveAndSchedule(context, json)
                            }

                            @JavascriptInterface
                            fun requestNotificationPermission() {
                                if (Build.VERSION.SDK_INT >= 33 &&
                                    checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)
                                        != PackageManager.PERMISSION_GRANTED
                                ) {
                                    runOnUiThread {
                                        requestPermissions(
                                            arrayOf(Manifest.permission.POST_NOTIFICATIONS), 7102
                                        )
                                    }
                                }
                            }
                        }, "AndroidApp")
                        loadUrl("https://appassets.androidplatform.net/assets/www/index.html")
                    }
                }
            )
        }
    }
}
