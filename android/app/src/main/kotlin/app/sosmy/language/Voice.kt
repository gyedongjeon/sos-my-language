package app.sosmy.language

import android.content.Context
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import java.util.Locale

/** Reads texts aloud with the phone's voices. Used on the main thread only. */
class Voice(context: Context) {
    private class Said(val id: String, val text: String, val locale: String, val done: (Int) -> Unit)

    private val main = Handler(Looper.getMainLooper())
    private var ready: Boolean? = null
    private var current: Said? = null
    private var lastId = 0

    private val engine: TextToSpeech = TextToSpeech(context) { status -> main.post { started(status) } }

    private fun started(status: Int) {
        ready = status == TextToSpeech.SUCCESS
        engine.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
            override fun onStart(id: String) = Unit
            override fun onDone(id: String) = over(id, 204)
            override fun onStop(id: String, interrupted: Boolean) = over(id, 204)
            override fun onError(id: String, code: Int) = over(id, 503)

            @Deprecated("Called by engines that give no code")
            override fun onError(id: String) = over(id, 503)
        })
        current?.let(::say)
    }

    /** Speaks, in place of what is being said; [done] is given 204 once it is over, or what went wrong. */
    fun speak(text: String, locale: String, done: (Int) -> Unit) {
        stop()
        val said = Said("${++lastId}", text, locale, done)
        current = said
        if (ready != null) say(said)
    }

    fun stop() {
        finish(204)
        if (ready == true) engine.stop()
    }

    fun close() {
        stop()
        engine.shutdown()
    }

    private fun say(said: Said) {
        if (ready != true || engine.setLanguage(Locale.forLanguageTag(said.locale)) < TextToSpeech.LANG_AVAILABLE) {
            return finish(501)
        }
        engine.setSpeechRate(0.95f)
        val text = said.text.take(TextToSpeech.getMaxSpeechInputLength())
        if (engine.speak(text, TextToSpeech.QUEUE_FLUSH, Bundle(), said.id) != TextToSpeech.SUCCESS) finish(503)
    }

    private fun over(id: String, status: Int) {
        main.post { if (current?.id == id) finish(status) }
    }

    private fun finish(status: Int) {
        val said = current ?: return
        current = null
        said.done(status)
    }
}
