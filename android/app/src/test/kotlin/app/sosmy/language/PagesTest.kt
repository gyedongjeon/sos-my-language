package app.sosmy.language

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class PagesTest {
    private val files = setOf("index.html", "assets/index.js", "THIRD_PARTY_NOTICES.txt")

    @Test
    fun aFileOfThePagesIsShown() {
        assertEquals("assets/index.js", Pages.file("/assets/index.js") { it in files })
    }

    @Test
    fun anyOtherAddressShowsTheApp() {
        assertEquals("index.html", Pages.file("/") { it in files })
        assertEquals("index.html", Pages.file("/settings") { it in files })
        assertEquals("index.html", Pages.file("/../secret") { true })
    }

    @Test
    fun filesHaveTheTypeTheBrowserExpects() {
        assertEquals("text/javascript", Pages.type("assets/index.js"))
        assertEquals("font/woff2", Pages.type("assets/a.woff2"))
        assertEquals("application/octet-stream", Pages.type("assets/a.unknown"))
    }

    @Test
    fun onlyThePagesAreTheAppsOwn() {
        assertTrue(Pages.isOwn("https", "appassets.androidplatform.net"))
        assertFalse(Pages.isOwn("http", "appassets.androidplatform.net"))
        assertFalse(Pages.isOwn("https", "appassets.androidplatform.net.example.org"))
        assertFalse(Pages.isOwn("https", null))
    }

    @Test
    fun onlyWebAddressesAreOpenedOutside() {
        assertTrue(Pages.opensOutside("https"))
        assertTrue(Pages.opensOutside("http"))
        for (scheme in listOf("intent", "file", "content", "javascript", "tel", null)) {
            assertFalse(Pages.opensOutside(scheme))
        }
    }
}
