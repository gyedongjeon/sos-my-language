package app.sosmy.language

/** What was heard so far. A phone stops listening at a pause, and is made to listen again until the
 * learner is done, so it comes in parts; the last may have been heard only in part. */
class Heard {
    private val parts = mutableListOf<String>()
    private var partial = ""

    val text: String get() = (parts + partial).filter { it.isNotEmpty() }.joinToString(" ")

    /** What is being said, as far as it was understood. */
    fun soFar(text: String?) {
        if (!text.isNullOrBlank()) partial = text.trim()
    }

    /** A part is over: as it was understood in the end or, without that, as far as it was before. */
    fun partOver(text: String?) {
        soFar(text)
        if (partial.isNotEmpty()) parts += partial
        partial = ""
    }
}
