package app.sosmy.language

import android.content.Context
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import android.util.Log
import java.util.Locale

/** Reads texts aloud with the phone's voices: those of the speech program set up on it or, where it
 * has none for the language, of another one on the phone. Used on the main thread only. */
class Voice(private val context: Context) {
    private class Said(val id: String, val text: String, val locale: String, val done: (Int) -> Unit) {
        // The programs that were not tried yet.
        var left = emptyList<Program>()
        // What to say when none of them can: 503 when one had the language, but failed.
        var problem = 501
    }

    private val main = Handler(Looper.getMainLooper())
    private val byName = mutableMapOf<String, Program>()
    private val preferred = Program(null)
    private var current: Said? = null
    private var speaking: Program? = null
    private var lastId = 0

    /** Speaks, in place of what is being said; [done] is given 204 once it is over, or what went wrong. */
    fun speak(text: String, locale: String, done: (Int) -> Unit) {
        stop()
        val said = Said("${++lastId}", text, locale, done)
        current = said
        preferred.whenStarted {
            if (current !== said) return@whenStarted
            val others = preferred.others().map { name -> byName.getOrPut(name) { Program(name) } }
            said.left = listOf(preferred) + others
            next(said)
        }
    }

    fun stop() {
        finish(204)
        speaking?.stop()
        speaking = null
    }

    fun close() {
        stop()
        (byName.values + preferred).forEach { it.close() }
    }

    private fun next(said: Said) {
        if (current !== said) return
        val program = said.left.firstOrNull() ?: return finish(said.problem)
        said.left = said.left.drop(1)
        program.whenStarted {
            if (current !== said) return@whenStarted
            speaking = program
            if (!program.say(said)) next(said)
        }
    }

    private fun finish(status: Int) {
        val said = current ?: return
        current = null
        said.done(status)
    }

    /** A speech program on the phone; without a name, the one set up on it. */
    private inner class Program(private val name: String?) : UtteranceProgressListener() {
        private var started = false
        private var works = false
        private val waiting = mutableListOf<() -> Unit>()
        private val speech: TextToSpeech = TextToSpeech(context, { status -> main.post { start(status) } }, name)

        init {
            // Some never say whether they work.
            main.postDelayed({ if (!started) start(TextToSpeech.ERROR) }, START_WAIT)
        }

        private fun start(status: Int) {
            if (status == TextToSpeech.SUCCESS) {
                works = true
                speech.setOnUtteranceProgressListener(this)
            }
            started = true
            val then = waiting.toList()
            waiting.clear()
            then.forEach { it() }
        }

        fun whenStarted(then: () -> Unit) {
            if (started) then() else waiting += then
        }

        /** The other programs on the phone. */
        fun others(): List<String> =
            if (works) speech.engines.map { it.name }.filter { it != speech.defaultEngine } else emptyList()

        /** Whether it speaks the language; a voice may be listed that still has to be downloaded. */
        private fun speaks(locale: Locale): Boolean =
            speech.setLanguage(locale) >= TextToSpeech.LANG_AVAILABLE &&
                speech.voice?.features?.contains(TextToSpeech.Engine.KEY_FEATURE_NOT_INSTALLED) != true

        fun say(said: Said): Boolean {
            if (!works || !speaks(Locale.forLanguageTag(said.locale))) {
                Log.i(TAG, "${name ?: speech.defaultEngine} has no voice for ${said.locale}")
                return false
            }
            speech.setSpeechRate(0.95f)
            val text = said.text.take(TextToSpeech.getMaxSpeechInputLength())
            if (speech.speak(text, TextToSpeech.QUEUE_FLUSH, Bundle(), said.id) == TextToSpeech.SUCCESS) return true
            said.problem = 503
            return false
        }

        fun stop() {
            if (works) speech.stop()
        }

        fun close() = speech.shutdown()

        private fun over(id: String) {
            main.post { if (current?.id == id) finish(204) }
        }

        private fun failed(id: String, code: Int) {
            Log.w(TAG, "Speaking failed with $code")
            main.post {
                val said = current?.takeIf { it.id == id } ?: return@post
                said.problem = 503
                next(said)
            }
        }

        override fun onStart(id: String) = Unit
        override fun onDone(id: String) = over(id)
        override fun onStop(id: String, interrupted: Boolean) = over(id)
        override fun onError(id: String, code: Int) = failed(id, code)

        @Deprecated("Called by programs that give no code")
        override fun onError(id: String) = failed(id, TextToSpeech.ERROR)
    }

    private companion object {
        const val TAG = "SosMyLanguage"
        const val START_WAIT = 5000L
    }
}
