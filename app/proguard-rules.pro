# WebView JavaScript tiltas: metodai kviečiami iš JS pagal vardą.
-keepclassmembers class * {
    @android.webkit.JavascriptInterface <methods>;
}
-keepattributes JavascriptInterface
