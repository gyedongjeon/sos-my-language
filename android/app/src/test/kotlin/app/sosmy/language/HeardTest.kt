package app.sosmy.language

import org.junit.Assert.assertEquals
import org.junit.Test

class HeardTest {
    private val heard = Heard()

    @Test
    fun nothingIsHeardAtFirst() = assertEquals("", heard.text)

    @Test
    fun thePartsBetweenPausesAreJoined() {
        heard.partOver("I went home")
        heard.partOver(" and slept ")
        assertEquals("I went home and slept", heard.text)
    }

    @Test
    fun aPartIsTakenAsUnderstoodInTheEnd() {
        heard.soFar("I want")
        heard.soFar("I want hole")
        heard.partOver("I went home")
        assertEquals("I went home", heard.text)
    }

    @Test
    fun aPartThatEndsWithoutAResultIsKeptAsFarAsItWasUnderstood() {
        heard.soFar("I went")
        heard.partOver(null)
        assertEquals("I went", heard.text)
    }

    @Test
    fun silenceAddsNothing() {
        heard.partOver("Hello")
        heard.partOver(null)
        heard.partOver("")
        assertEquals("Hello", heard.text)
    }
}
