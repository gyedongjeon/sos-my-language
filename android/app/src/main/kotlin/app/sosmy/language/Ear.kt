package app.sosmy.language

import android.annotation.SuppressLint
import android.content.Context
import android.content.Intent
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.util.Log

/** Writes down what the learner says with the phone's speech recognition: on the phone itself where
 * that can be done for the language, else with the service set up on it. Used on the main thread only. */
class Ear(private val context: Context) {
    private val main = Handler(Looper.getMainLooper())
    private var session: Session? = null

    /** Starts listening; [started] is given 204 once the phone listens, or what went wrong. */
    fun listen(locale: String, started: (Int) -> Unit) {
        forget()
        val onPhone = Build.VERSION.SDK_INT >= Build.VERSION_CODES.S && SpeechRecognizer.isOnDeviceRecognitionAvailable(context)
        if (!onPhone && !SpeechRecognizer.isRecognitionAvailable(context)) return started(501)
        val new = Session(locale, onPhone, started)
        session = new
        new.begin()
        // Some recognition services never answer.
        main.postDelayed({ new.giveUpStarting() }, START_WAIT)
    }

    /** Stops listening; [answer] is given 200 and what was heard, or what went wrong. */
    fun heard(answer: (Int, String) -> Unit) {
        val session = session ?: return answer(503, "")
        session.finish(answer)
    }

    /** Stops listening, and drops what was heard. */
    fun forget() {
        val session = session ?: return
        session.drop()
    }

    private inner class Session(
        private val locale: String,
        private var onPhone: Boolean,
        private var started: ((Int) -> Unit)?,
    ) : RecognitionListener {
        private val heard = Heard()
        private var recognizer: SpeechRecognizer? = null
        private var answer: ((Int, String) -> Unit)? = null
        private var problem: Int? = null
        // How often in a row the recognizer was busy.
        private var retries = 0
        // Whether the recognizer is at work on a part.
        private var busy = false

        fun begin() {
            if (session !== this) return
            val recognizer = recognizer ?: create().also { recognizer = it }
            busy = true
            recognizer.startListening(
                Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
                    .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                    .putExtra(RecognizerIntent.EXTRA_LANGUAGE, locale)
                    .putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true)
                    // A learner thinks between words; phones take these only as a wish.
                    .putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS, PAUSE)
                    .putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_POSSIBLY_COMPLETE_SILENCE_LENGTH_MILLIS, PAUSE),
            )
        }

        private fun create(): SpeechRecognizer {
            val made = if (onPhone && Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                SpeechRecognizer.createOnDeviceSpeechRecognizer(context)
            } else {
                SpeechRecognizer.createSpeechRecognizer(context)
            }
            made.setRecognitionListener(this)
            return made
        }

        fun finish(then: (Int, String) -> Unit) {
            answer = then
            if (!busy) return end()
            recognizer?.stopListening()
            // Some phones never say that they are done.
            main.postDelayed({ if (session === this) partOver(null) }, LAST_WAIT)
        }

        fun drop() {
            started?.invoke(503)
            started = null
            answer?.invoke(503, "")
            answer = null
            close()
        }

        fun giveUpStarting() {
            if (session === this && started != null) drop()
        }

        private fun end() {
            val failed = problem
            val text = heard.text
            val then = answer ?: return
            answer = null
            close()
            if (failed != null && text.isEmpty()) then(failed, "") else then(200, text)
        }

        private fun close() {
            if (session === this) session = null
            recognizer?.destroy()
            recognizer = null
        }

        private fun partOver(text: String?) {
            busy = false
            heard.partOver(text)
            // Until the learner is done; a moment later, as some phones are not ready at once.
            if (answer != null) end() else main.postDelayed({ if (answer == null && !busy) begin() }, RESTART)
        }

        private fun ready() {
            started?.invoke(204)
            started = null
        }

        override fun onReadyForSpeech(params: Bundle?) {
            if (session !== this) return
            retries = 0
            ready()
        }

        override fun onPartialResults(results: Bundle?) {
            if (session === this) heard.soFar(best(results))
        }

        override fun onResults(results: Bundle?) {
            if (session === this) partOver(best(results))
        }

        override fun onError(error: Int) {
            if (session !== this) return
            when {
                error == SpeechRecognizer.ERROR_NO_MATCH || error == SpeechRecognizer.ERROR_SPEECH_TIMEOUT -> {
                    ready()
                    partOver(null)
                }
                // A recognizer asked again at once may still be busy.
                started == null && error in BUSY && retries < RETRIES -> {
                    retries++
                    partOver(null)
                }
                // The language is not on the phone: the service set up on it may know it. Not for any
                // other failure, as the learner's voice then leaves the phone.
                onPhone && error in NO_LANGUAGE && SpeechRecognizer.isRecognitionAvailable(context) -> {
                    onPhone = false
                    recognizer?.destroy()
                    recognizer = null
                    busy = false
                    heard.partOver(null)
                    if (answer != null) end() else begin()
                }
                else -> {
                    Log.w(TAG, "Speech recognition failed with $error")
                    busy = false
                    heard.partOver(null)
                    problem = if (error == SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS) 403 else 503
                    val first = started
                    if (first != null) {
                        started = null
                        close()
                        first(problem!!)
                    } else {
                        // Told when the learner is done.
                        end()
                    }
                }
            }
        }

        private fun best(results: Bundle?): String? =
            results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull()

        override fun onBeginningOfSpeech() = Unit
        override fun onRmsChanged(rmsdB: Float) = Unit
        override fun onBufferReceived(buffer: ByteArray?) = Unit
        override fun onEndOfSpeech() = Unit
        override fun onEvent(eventType: Int, params: Bundle?) = Unit
    }

    private companion object {
        const val TAG = "SosMyLanguage"
        const val PAUSE = 3000L
        const val RESTART = 150L
        const val START_WAIT = 8000L
        const val LAST_WAIT = 4000L
        const val RETRIES = 5
        val BUSY = setOf(SpeechRecognizer.ERROR_RECOGNIZER_BUSY, SpeechRecognizer.ERROR_CLIENT)

        @SuppressLint("InlinedApi")
        val NO_LANGUAGE = setOf(SpeechRecognizer.ERROR_LANGUAGE_NOT_SUPPORTED, SpeechRecognizer.ERROR_LANGUAGE_UNAVAILABLE)
    }
}
