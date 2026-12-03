package app.sosmy.language

/** Where the pages are shown from. No such server is asked: the app answers for it. */
object Pages {
    // Reserved by Google for apps that show their own files.
    const val HOST = "appassets.androidplatform.net"
    const val ORIGIN = "https://$HOST"

    private val TYPES = mapOf(
        "html" to "text/html",
        "js" to "text/javascript",
        "css" to "text/css",
        "svg" to "image/svg+xml",
        "png" to "image/png",
        "woff2" to "font/woff2",
        "txt" to "text/plain",
    )

    /** The file for a path: itself, or the app's page, whose router takes any other path. */
    fun file(path: String, exists: (String) -> Boolean): String {
        val file = path.removePrefix("/")
        return if (file.isNotEmpty() && ".." !in file && exists(file)) file else "index.html"
    }

    fun type(file: String): String = TYPES[file.substringAfterLast('.')] ?: "application/octet-stream"

    fun isOwn(scheme: String?, host: String?): Boolean = scheme == "https" && host == HOST

    /** Whether an address may be handed to the phone's browser. */
    fun opensOutside(scheme: String?): Boolean = scheme == "https" || scheme == "http"
}
