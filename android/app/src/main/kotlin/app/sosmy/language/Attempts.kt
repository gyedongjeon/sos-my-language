package app.sosmy.language

/** The order in which the speech programs are tried for a text: [first], then each of [all] once. */
class Attempts<T : Any>(first: T, all: List<T>) {
    private val left = ArrayDeque((listOf(first) + all).distinct())

    /** What to say when none of them can: 503 when one had the language, but failed. */
    var problem = 501
        private set

    fun next(): T? = left.removeFirstOrNull()

    fun failed() {
        problem = 503
    }
}
