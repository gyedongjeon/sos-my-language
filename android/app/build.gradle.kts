plugins {
    id("com.android.application")
    id("com.chaquo.python")
}

// One version for the whole project (docs/git-workflow/versioning.md): the frontend's.
val appVersion = Regex("\"version\": \"(\\d+)\\.(\\d+)\\.(\\d+)\"")
    .find(rootDir.resolve("../frontend/package.json").readText())!!
val (major, minor, patch) = appVersion.destructured

// The key releases are signed with, from the environment; without it a release stays unsigned.
val keystore: String? = System.getenv("SOS_ANDROID_KEYSTORE")

android {
    namespace = "app.sosmy.language"
    compileSdk = 36

    defaultConfig {
        applicationId = "app.sosmy.language"
        minSdk = 26
        targetSdk = 36
        versionCode = major.toInt() * 10000 + minor.toInt() * 100 + patch.toInt()
        versionName = "$major.$minor.$patch"
        // Phones. For an emulator on an Intel computer: -Pabi=x86_64
        ndk { abiFilters += (findProperty("abi") as String? ?: "arm64-v8a") }
    }

    signingConfigs {
        if (keystore != null) {
            create("release") {
                storeFile = file(keystore)
                storePassword = System.getenv("SOS_ANDROID_KEYSTORE_PASSWORD")
                keyAlias = System.getenv("SOS_ANDROID_KEY_ALIAS")
                keyPassword = System.getenv("SOS_ANDROID_KEYSTORE_PASSWORD")
            }
        }
    }
    buildTypes {
        release { signingConfig = signingConfigs.findByName("release") }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    sourceSets["main"].assets.srcDir(layout.buildDirectory.dir("pages").get().asFile)
}

// The part of the backend the app runs (see `bridge.py`).
val backend by tasks.registering(Sync::class) {
    from("../../backend") {
        include("app/**/*.py")
        exclude("app/main.py", "app/via_litellm.py", "app/models.py", "app/speech.py", "app/transcribe.py", "app/downloads.py")
    }
    into(layout.buildDirectory.dir("backend"))
}

// What reads subtitles from YouTube and searches it, and what that needs itself: all Python alone,
// in the versions the desktop has.
val lock = rootDir.resolve("../backend/uv.lock").readText()
val packages = listOf(
    "youtube-transcript-api", "yt-dlp", "requests", "certifi", "charset-normalizer", "idna", "urllib3", "defusedxml",
).map { name ->
    val version = Regex("name = \"$name\"\nversion = \"([^\"]+)\"").find(lock)
    "$name==" + checkNotNull(version) { "$name is not in uv.lock" }.groupValues[1]
}

// The built frontend (`npm run build`), under `pages/` in the app's assets.
val pages by tasks.registering(Sync::class) {
    val dist = rootDir.resolve("../frontend/dist")
    doFirst { check(dist.resolve("index.html").isFile) { "Build the frontend first: npm run build" } }
    from(dist)
    into(layout.buildDirectory.dir("pages/pages"))
}

tasks.configureEach {
    if (name == "preBuild" || name.endsWith("PythonSources")) dependsOn(backend, pages)
}

chaquopy {
    defaultConfig {
        // That of backend/.python-version.
        version = rootDir.resolve("../backend/.python-version").readText().trim()
        pip {
            options("--no-deps")
            packages.forEach { install(it) }
        }
    }
    sourceSets["main"].srcDir(layout.buildDirectory.dir("backend").get().asFile)
}

dependencies {
    implementation("androidx.activity:activity:1.10.1")
    implementation("androidx.core:core:1.16.0")
    implementation("androidx.webkit:webkit:1.14.0")
    testImplementation("junit:junit:4.13.2")
}
