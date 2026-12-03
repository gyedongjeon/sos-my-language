package app.sosmy.language

import android.Manifest
import android.annotation.SuppressLint
import android.content.ActivityNotFoundException
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Bundle
import android.provider.Settings
import android.speech.tts.TextToSpeech
import android.util.Log
import android.view.ViewGroup.LayoutParams
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import androidx.activity.ComponentActivity
import androidx.activity.OnBackPressedCallback
import androidx.activity.result.contract.ActivityResultContracts
import androidx.core.view.ViewCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.webkit.JavaScriptReplyProxy
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import org.json.JSONObject
import java.io.ByteArrayInputStream
import java.util.concurrent.Executors

/** Shows the pages, answers their requests, and does for them what a browser would. */
class MainActivity : ComponentActivity() {
    private lateinit var web: WebView
    private val requests = Executors.newFixedThreadPool(8)
    private val voice by lazy { Voice(this) }
    private val ear by lazy { Ear(this) }
    // The answers to requests to listen, until the learner has said whether the microphone may be used.
    private val asking = mutableListOf<(Boolean) -> Unit>()

    private val askForMicrophone = registerForActivityResult(ActivityResultContracts.RequestPermission()) { allowed ->
        val waiting = asking.toList()
        asking.clear()
        waiting.forEach { it(allowed) }
    }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        WindowCompat.setDecorFitsSystemWindows(window, false)
        WindowCompat.getInsetsController(window, window.decorView).apply {
            isAppearanceLightStatusBars = false
            isAppearanceLightNavigationBars = false
        }
        web = WebView(this)
        web.settings.javaScriptEnabled = true
        web.settings.domStorageEnabled = true
        // A sentence of a video is played by the pages' own buttons, outside of YouTube's player.
        web.settings.mediaPlaybackRequiresUserGesture = false
        web.settings.allowFileAccess = false
        web.settings.allowContentAccess = false
        web.webViewClient = Client()

        val frame = FrameLayout(this)
        frame.addView(web, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))
        // The pages stay clear of the phone's bars, its camera, and the keyboard.
        ViewCompat.setOnApplyWindowInsetsListener(frame) { view, insets ->
            val bars = insets.getInsets(
                WindowInsetsCompat.Type.systemBars() or
                    WindowInsetsCompat.Type.displayCutout() or
                    WindowInsetsCompat.Type.ime(),
            )
            view.setPadding(bars.left, bars.top, bars.right, bars.bottom)
            WindowInsetsCompat.CONSUMED
        }
        setContentView(frame)

        if (!WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_LISTENER)) {
            web.loadData("Update Android System WebView to use SOS My Language.", "text/plain", "utf-8")
            return
        }
        // Given to the pages only, never to anything else shown in it.
        WebViewCompat.addWebMessageListener(web, "sosNative", setOf(Pages.ORIGIN)) { _, message, origin, isMainFrame, reply ->
            val text = message.data
            if (isMainFrame && Pages.isOwn(origin.scheme, origin.host) && text != null) receive(text, reply)
        }
        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() = goBack()
        })
        web.loadUrl("${Pages.ORIGIN}/")
    }

    override fun onStart() {
        super.onStart()
        web.onResume()
    }

    override fun onStop() {
        // Nothing is heard, said, or played while the app is not on the screen.
        ear.forget()
        voice.stop()
        web.onPause()
        super.onStop()
    }

    override fun onDestroy() {
        requests.shutdown()
        ear.forget()
        voice.close()
        web.destroy()
        super.onDestroy()
    }

    private fun receive(text: String, reply: JavaScriptReplyProxy) {
        val message = JSONObject(text)
        val id = message.getInt("id")
        fun answer(status: Int, body: String = "") {
            val sent = JSONObject().put("id", id).put("status", status).put("body", body).toString()
            if (!isDestroyed) reply.postMessage(sent)
        }
        message.optJSONObject("speak")?.let { said ->
            ear.forget()
            return voice.speak(said.getString("text"), said.getString("locale")) { answer(it) }
        }
        message.optJSONObject("listen")?.let { wanted ->
            voice.stop()
            return withMicrophone { allowed ->
                if (allowed) ear.listen(wanted.getString("locale")) { answer(it) } else answer(403)
            }
        }
        if (message.has("heard")) {
            return ear.heard { status, text -> answer(status, JSONObject().put("text", text).toString()) }
        }
        if (message.has("voices")) {
            openVoices()
            return answer(204)
        }
        if (message.has("silence") || message.has("deaf")) {
            if (message.has("silence")) voice.stop() else ear.forget()
            return answer(204)
        }
        val body = if (message.isNull("body")) null else message.getString("body")
        requests.execute {
            val answered = Backend.handle(message.getString("method"), message.getString("path"), body)
            runOnUiThread { answer(answered.status, String(answered.body)) }
        }
    }

    private fun withMicrophone(then: (Boolean) -> Unit) {
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) return then(true)
        asking += then
        if (asking.size == 1) askForMicrophone.launch(Manifest.permission.RECORD_AUDIO)
    }

    /** Shows where voices are added, as far as the phone has such a screen. */
    private fun openVoices() {
        for (action in listOf("com.android.settings.TTS_SETTINGS", TextToSpeech.Engine.ACTION_INSTALL_TTS_DATA, Settings.ACTION_SETTINGS)) {
            try {
                return startActivity(Intent(action))
            } catch (e: Exception) {
                // Not there, or not for other apps: the next one.
                Log.w(TAG, "$action could not be opened", e)
            }
        }
    }

    private fun goBack() {
        web.evaluateJavascript("!!(window.sosBack && window.sosBack())") { handled ->
            if (handled == "true") return@evaluateJavascript
            if (web.canGoBack()) web.goBack() else moveTaskToBack(true)
        }
    }

    private inner class Client : WebViewClient() {
        override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? {
            val url = request.url
            if (!Pages.isOwn(url.scheme, url.host)) return null
            val path = url.path ?: "/"
            // Requests come over the port alone.
            if (path.startsWith("/api/")) return response(404, "text/plain", ByteArray(0))
            val file = Pages.file(path) { exists(it) }
            return response(200, Pages.type(file), assets.open("pages/$file").use { it.readBytes() })
        }

        private fun exists(file: String): Boolean = try {
            assets.open("pages/$file").close()
            true
        } catch (_: java.io.IOException) {
            false
        }

        private fun response(status: Int, type: String, body: ByteArray) =
            WebResourceResponse(type, "utf-8", status, if (status < 400) "OK" else "Failed", emptyMap<String, String>(), ByteArrayInputStream(body))

        override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
            val url = request.url
            if (!request.isForMainFrame || Pages.isOwn(url.scheme, url.host)) return false
            if (Pages.opensOutside(url.scheme)) {
                try {
                    startActivity(Intent(Intent.ACTION_VIEW, url))
                } catch (e: ActivityNotFoundException) {
                    Log.w(TAG, "No browser to open a link with", e)
                }
            }
            return true
        }
    }

    private companion object {
        const val TAG = "SosMyLanguage"
    }
}
