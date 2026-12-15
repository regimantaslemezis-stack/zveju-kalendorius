plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
}

android {
    namespace = "lt.zvejukalendorius"
    compileSdk = 35

    // Fixed signing key for every build, so Android accepts update
    // installs. The keystore file and password come from GitHub Actions
    // secrets (decoded by the workflow before the build); nothing secret
    // is committed. Do not change this key, or users will have to
    // uninstall before updating again.
    signingConfigs {
        create("fixed") {
            storeFile = file("zveju-release.p12")
            storePassword = System.getenv("ZVEJU_KEYSTORE_PASSWORD")
            keyAlias = System.getenv("ZVEJU_KEY_ALIAS") ?: "zveju"
            keyPassword = System.getenv("ZVEJU_KEYSTORE_PASSWORD")
            storeType = "PKCS12"
        }
    }

    defaultConfig {
        applicationId = "lt.zvejukalendorius"
        minSdk = 26
        targetSdk = 35
        versionCode = providers.gradleProperty("versionCode").orElse("1").get().toInt()
        versionName = providers.gradleProperty("versionName").orElse("1.0.1").get()
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }
    buildTypes {
        debug {
            signingConfig = signingConfigs.getByName("fixed")
            // Saugumas: platinamas APK neturi būti debuggable net jei
            // workflow dar paleidžia assembleDebug.
            isDebuggable = false
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
        release {
            signingConfig = signingConfigs.getByName("fixed")
            isDebuggable = false
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }
    buildFeatures { compose = true }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}

dependencies {
    implementation(platform("androidx.compose:compose-bom:2024.12.01"))
    implementation("androidx.activity:activity-compose:1.10.0")
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.ui:ui-tooling-preview")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.ui:ui-graphics")
    implementation("androidx.webkit:webkit:1.12.1")
    implementation("androidx.core:core-ktx:1.15.0")
    debugImplementation("androidx.compose.ui:ui-tooling")
    testImplementation("junit:junit:4.13.2")
}
