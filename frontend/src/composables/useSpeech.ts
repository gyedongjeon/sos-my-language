import { ref } from 'vue'
import { isNative, NativeProblem, speakNative, stopSpeakingNative } from '../native'
import { t } from '../i18n'
import { useSettingsStore } from '../stores/settings'

// Reads text aloud with the backend's local voice of the language being practised, falling back
// to the browser's built-in voice (Web Speech API) when the backend cannot produce audio. In the
// Android app the phone reads.
export function useSpeech() {
  const settings = useSettingsStore()
  const browserVoice = 'speechSynthesis' in window
  const speaking = ref(false)
  let audio: HTMLAudioElement | null = null
  let audioUrl: string | null = null
  // Bumped on every speak()/stop() so a slow, superseded request never starts playing.
  let request = 0

  function release() {
    audio?.pause()
    audio = null
    if (audioUrl) URL.revokeObjectURL(audioUrl)
    audioUrl = null
  }

  function stop() {
    request++
    if (isNative() && speaking.value) stopSpeakingNative()
    release()
    if (browserVoice) window.speechSynthesis.cancel()
    speaking.value = false
  }

  function speakWithBrowser(text: string) {
    if (!browserVoice) {
      speaking.value = false
      return
    }
    const utter = new SpeechSynthesisUtterance(text)
    utter.lang = settings.learning?.locale ?? 'en-US'
    utter.rate = 0.95
    utter.onend = utter.onerror = () => (speaking.value = false)
    window.speechSynthesis.speak(utter)
  }

  async function speakWithPhone(text: string) {
    const mine = request
    // What an earlier try said may no longer hold.
    if (settings.error === t('speech.noVoice', { language: settings.learningName })) settings.error = null
    try {
      await speakNative(text, settings.learning?.locale ?? 'en-US')
    } catch (e) {
      if (mine === request && e instanceof NativeProblem) {
        settings.error = t('speech.noVoice', { language: settings.learningName })
      }
    }
    if (mine === request) speaking.value = false
  }

  async function speak(text: string) {
    if (!text) return
    stop()
    const mine = request
    speaking.value = true
    if (isNative()) return speakWithPhone(text)
    try {
      const res = await fetch('/api/speech', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
      })
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const blob = await res.blob()
      if (mine !== request) return
      audioUrl = URL.createObjectURL(blob)
      audio = new Audio(audioUrl)
      audio.onended = () => {
        if (mine === request) stop()
      }
      await audio.play()
    } catch {
      // Backend voice unavailable, or the browser blocked playback: use the built-in voice.
      if (mine !== request) return
      release()
      speakWithBrowser(text)
    }
  }

  return { supported: true, speaking, speak, stop }
}
