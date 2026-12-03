package app.sosmy.language

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class AttemptsTest {
    private val attempts = Attempts("samsung", listOf("samsung", "google"))

    @Test
    fun theProgramSetUpIsTriedFirstAndEveryProgramOnce() {
        assertEquals(listOf("samsung", "google", null), List(3) { attempts.next() })
    }

    @Test
    fun withoutOtherProgramsOnlyTheOneSetUpIsTried() {
        val alone = Attempts("samsung", emptyList())
        alone.next()
        assertNull(alone.next())
    }

    @Test
    fun noVoiceAnywhereIsReportedAsNoVoice() = assertEquals(501, attempts.problem)

    @Test
    fun aVoiceThatFailedIsReportedAsAFailure() {
        attempts.failed()
        attempts.next()
        assertEquals(503, attempts.problem)
    }
}
