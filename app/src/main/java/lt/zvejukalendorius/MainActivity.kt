package lt.zvejukalendorius

import android.annotation.SuppressLint
import android.Manifest
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.content.Context
import android.content.res.Configuration
import android.content.Intent
import android.location.Location
import android.location.LocationListener
import android.location.LocationManager
import android.net.Uri
import android.os.Handler
import android.os.Looper
import android.webkit.JavascriptInterface
import android.webkit.WebChromeClient
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.activity.ComponentActivity
import androidx.activity.OnBackPressedCallback
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.ui.Modifier
import androidx.compose.ui.viewinterop.AndroidView
import androidx.webkit.WebViewAssetLoader
import java.net.URL
import javax.net.ssl.HttpsURLConnection
import org.json.JSONObject

class MainActivity : ComponentActivity() {
    private var webViewRef: WebView? = null
    private var locationListener: LocationListener? = null
    private var locationDone = true
    private val locationHandler = Handler(Looper.getMainLooper())
    private var locationTimeout: Runnable? = null

    override fun onConfigurationChanged(newConfig: Configuration) {
        super.onConfigurationChanged(newConfig)
        webViewRef?.evaluateJavascript(
            "window.__systemThemeChanged && window.__systemThemeChanged()", null
        )
    }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        // „Atgal“ pirmiausia uždaro pilno ekrano režimus (inspektorių),
        // o ne išmeta iš programėlės.
        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                val wv = webViewRef
                if (wv == null) { finish(); return }
                wv.evaluateJavascript(
                    "window.__handleBack ? window.__handleBack() : false"
                ) { result ->
                    if (result != "true") finish()
                }
            }
        })
        super.onCreate(savedInstanceState)
        setContent {
            AndroidView(
                modifier = Modifier.fillMaxSize(),
                factory = { context ->
                    val assetLoader = WebViewAssetLoader.Builder()
                        .addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(context))
                        .build()
                    WebView.setWebContentsDebuggingEnabled(false)
                    WebView(context).apply {
                        webViewRef = this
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
                                // Saugumas: viduje lieka tik programėlės turinys,
                                // http/https atidaromi išorėje, visi kiti scheme
                                // (intent:, file:, javascript: ir pan.) blokuojami.
                                if (uri.scheme == "https" &&
                                    uri.host == "appassets.androidplatform.net"
                                ) {
                                    return false
                                }
                                if (uri.scheme == "https" || uri.scheme == "http") {
                                    try {
                                        context.startActivity(Intent(Intent.ACTION_VIEW, uri))
                                    } catch (e: Exception) {
                                        // Nėra programėlės nuorodai atidaryti.
                                    }
                                }
                                return true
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
                            fun isSystemDark(): Boolean =
                                (context.resources.configuration.uiMode and
                                    Configuration.UI_MODE_NIGHT_MASK) ==
                                    Configuration.UI_MODE_NIGHT_YES

                            @JavascriptInterface
                            fun syncReminders(json: String) {
                                ReminderScheduler.saveAndSchedule(context, json)
                            }

                            // GPS „Artimiausi telkiniai": leidimo prašoma tik
                            // paspaudus mygtuką. Vieta naudojama tik telefone
                            // (atstumams skaičiuoti), niekur nesiunčiama.
                            @JavascriptInterface
                            fun requestLocation() {
                                runOnUiThread { requestLocationInternal() }
                            }


                            // LHMT (api.meteo.lt) neturi CORS antraštės, todėl
                            // WebView fetch tyliai blokuojamas. Užklausą daro
                            // Android pusė, tik https ir tik api.meteo.lt.
                            @JavascriptInterface
                            fun fetchJson(url: String, callbackId: String) {
                                Thread {
                                    var body: String? = null
                                    try {
                                        val u = URL(url)
                                        if (u.protocol == "https" && u.host == "api.meteo.lt") {
                                            val conn = u.openConnection() as HttpsURLConnection
                                            conn.connectTimeout = 10000
                                            conn.readTimeout = 10000
                                            conn.requestMethod = "GET"
                                            if (conn.responseCode in 200..299) {
                                                body = conn.inputStream.bufferedReader()
                                                    .use { it.readText() }
                                            }
                                            conn.disconnect()
                                        }
                                    } catch (e: Exception) {
                                        body = null
                                    }
                                    val payload = if (body != null) JSONObject.quote(body) else "null"
                                    val id = JSONObject.quote(callbackId)
                                    runOnUiThread {
                                        webViewRef?.evaluateJavascript(
                                            "window.onFetchJsonResult && " +
                                                "window.onFetchJsonResult($id, $payload)",
                                            null
                                        )
                                    }
                                }.start()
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

    private fun hasLocationPermission(): Boolean =
        checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) ==
            PackageManager.PERMISSION_GRANTED ||
        checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION) ==
            PackageManager.PERMISSION_GRANTED

    private fun requestLocationInternal() {
        if (hasLocationPermission()) {
            fetchLocation()
        } else {
            requestPermissions(
                arrayOf(
                    Manifest.permission.ACCESS_FINE_LOCATION,
                    Manifest.permission.ACCESS_COARSE_LOCATION
                ), 7103
            )
        }
    }

    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<String>,
        grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == 7103) {
            if (hasLocationPermission()) fetchLocation()
            else sendLocationError("denied")
        }
    }

    @SuppressLint("MissingPermission")
    private fun fetchLocation() {
        if (!hasLocationPermission()) {
            sendLocationError("denied")
            return
        }
        val lm = getSystemService(Context.LOCATION_SERVICE) as? LocationManager
        if (lm == null) {
            sendLocationError("unavailable")
            return
        }
        val providers = listOf(
            LocationManager.GPS_PROVIDER,
            LocationManager.NETWORK_PROVIDER
        ).filter { try { lm.isProviderEnabled(it) } catch (e: Exception) { false } }
        if (providers.isEmpty()) {
            sendLocationError("unavailable")
            return
        }
        var lastKnown: Location? = null
        for (provider in providers) {
            try {
                val loc = lm.getLastKnownLocation(provider)
                val prev = lastKnown
                if (loc != null && (prev == null || loc.time > prev.time)) {
                    lastKnown = loc
                }
            } catch (e: Exception) { /* ignore */ }
        }
        // Šviežia paskutinė žinoma vieta (<5 min) - grąžiname iš karto.
        val fresh = lastKnown
        if (fresh != null &&
            System.currentTimeMillis() - fresh.time < 5 * 60 * 1000
        ) {
            sendLocationResult(fresh.latitude, fresh.longitude, fresh.time)
            return
        }
        locationDone = false
        val listener = object : LocationListener {
            override fun onLocationChanged(location: Location) {
                finishLocation(location.latitude, location.longitude, location.time, null)
            }
            @Deprecated("Deprecated in Java")
            override fun onStatusChanged(provider: String?, status: Int, extras: Bundle?) {}
            override fun onProviderEnabled(provider: String) {}
            override fun onProviderDisabled(provider: String) {}
        }
        locationListener = listener
        var requested = false
        for (provider in providers) {
            try {
                lm.requestLocationUpdates(provider, 0L, 0f, listener, Looper.getMainLooper())
                requested = true
            } catch (e: Exception) { /* ignore */ }
        }
        if (!requested) {
            val fallback = lastKnown
            if (fallback != null) {
                sendLocationResult(fallback.latitude, fallback.longitude, fallback.time)
            } else {
                sendLocationError("unavailable")
            }
            return
        }
        val timeout = Runnable {
            // Per 10 s naujos vietos negavome: senesnė žinoma arba klaida.
            val fallback = lastKnown
            if (fallback != null) {
                finishLocation(fallback.latitude, fallback.longitude, fallback.time, null)
            } else {
                finishLocation(0.0, 0.0, 0L, "timeout")
            }
        }
        locationTimeout = timeout
        locationHandler.postDelayed(timeout, 10000)
    }

    private fun finishLocation(lat: Double, lon: Double, timeMs: Long, error: String?) {
        if (locationDone) return
        locationDone = true
        locationTimeout?.let { locationHandler.removeCallbacks(it) }
        locationTimeout = null
        val listener = locationListener
        locationListener = null
        if (listener != null) {
            try {
                val lm = getSystemService(Context.LOCATION_SERVICE) as? LocationManager
                lm?.removeUpdates(listener)
            } catch (e: Exception) { /* ignore */ }
        }
        if (error != null) sendLocationError(error) else sendLocationResult(lat, lon, timeMs)
    }

    private fun sendLocationResult(lat: Double, lon: Double, timeMs: Long) {
        // Vietos amzius sekundemis: JS ji parodo ekrane ir perspeja
        // del senos vietos (pvz., fallback po timeout).
        val ageSec = if (timeMs > 0) {
            ((System.currentTimeMillis() - timeMs) / 1000).coerceAtLeast(0)
        } else -1
        runOnUiThread {
            webViewRef?.evaluateJavascript(
                "window.onLocationResult && window.onLocationResult($lat, $lon, $ageSec)", null
            )
        }
    }

    private fun sendLocationError(code: String) {
        runOnUiThread {
            webViewRef?.evaluateJavascript(
                "window.onLocationError && window.onLocationError('$code')", null
            )
        }
    }
}
