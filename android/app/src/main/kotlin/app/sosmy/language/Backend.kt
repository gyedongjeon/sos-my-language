package app.sosmy.language

import com.chaquo.python.PyObject
import com.chaquo.python.Python

/** The backend, in the app itself (backend/app/bridge.py). Its calls block: not for the main thread. */
object Backend {
    class Answer(val status: Int, val body: ByteArray, val headers: Map<String, String>)

    private val bridge: PyObject by lazy {
        val python = Python.getInstance()
        // First: it decides what the routes run on.
        python.getModule("app.bridge").also { python.getModule("app.db").callAttr("init_db") }
    }

    fun handle(method: String, address: String, body: String? = null): Answer {
        val answer = bridge.callAttr("handle", method, address, body)
        return Answer(
            answer.getValue("status").toInt(),
            answer.getValue("body").toJava(ByteArray::class.java),
            answer.getValue("headers").asMap().entries.associate { (name, value) -> "$name" to "$value" },
        )
    }
}
