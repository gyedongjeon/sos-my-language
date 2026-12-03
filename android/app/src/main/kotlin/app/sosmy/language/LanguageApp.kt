package app.sosmy.language

import android.app.Application
import android.system.Os
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform

class LanguageApp : Application() {
    override fun onCreate() {
        super.onCreate()
        // Read by the backend when it is imported (backend/app/paths.py).
        Os.setenv("SOS_MY_LANGUAGE_DATA_DIR", filesDir.resolve("data").path, true)
        Python.start(AndroidPlatform(this))
    }
}
