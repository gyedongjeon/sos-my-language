import { ref } from 'vue'
import { t } from '../i18n'
import { heard, isNative, listen, NativeProblem, stopListening } from '../native'
import { useSettingsStore } from '../stores/settings'
import type { Spoken } from '../transcribe'

/** Why recording could not start, in words the learner can act on. */
export function micProblem(failure: unknown): string {
  if (failure instanceof NativeProblem && failure.status !== 403) {
    return t('mic.noRecognition', { language: useSettingsStore().learningName })
  }
  const name = failure instanceof Error ? failure.name : ''
  if (name === 'NotFoundError') return t('mic.notFound')
  if (name === 'NotAllowedError') {
    return t('mic.notAllowed')
  }
  if (name === 'NotReadableError') return t('mic.notReadable')
  return name ? t('mic.unavailableNamed', { name }) : t('mic.unavailable')
}

// Has the phone listen, in the Android app: it writes down what it hears while the learner speaks.
function useNativeRecorder() {
  const recording = ref(false)

  async function start() {
    if (recording.value) return
    await listen(useSettingsStore().learning?.locale ?? 'en-US')
    recording.value = true
  }

  // What was heard is still on its way: the page goes on and shows that it is waiting.
  async function stop(): Promise<Spoken | null> {
    if (!recording.value) return null
    recording.value = false
    return { heard: heard() }
  }

  function release() {
    if (recording.value) stopListening()
    recording.value = false
  }

  return { recording, start, stop, release }
}

// Records the microphone. The stream is opened on the first recording and kept until
// release(), so later recordings start at once.
export function useRecorder() {
  if (isNative()) return useNativeRecorder()
  const recording = ref(false)
  let stream: MediaStream | null = null
  let recorder: MediaRecorder | null = null
  let chunks: Blob[] = []

  /** Rejects when the microphone is unavailable or access to it was denied. */
  async function start() {
    if (recording.value) return
    stream ??= await navigator.mediaDevices.getUserMedia({ audio: true })
    chunks = []
    recorder = new MediaRecorder(stream)
    recorder.ondataavailable = (e) => {
      if (e.data.size) chunks.push(e.data)
    }
    recorder.start()
    recording.value = true
  }

  /** Resolves with the recorded audio, or null when nothing was recorded. */
  function stop(): Promise<Spoken | null> {
    return new Promise((resolve) => {
      const current = recorder
      recorder = null
      recording.value = false
      if (!current || current.state === 'inactive') return resolve(null)
      current.onstop = () => resolve(chunks.length ? new Blob(chunks, { type: current.mimeType }) : null)
      current.stop()
    })
  }

  /** Stops recording and turns the microphone off. */
  function release() {
    void stop()
    stream?.getTracks().forEach((track) => track.stop())
    stream = null
  }

  return { recording, start, stop, release }
}
