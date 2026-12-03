import { api } from './api'

/** What was heard, and how clearly it was spoken where that is measured. */
export interface Transcript {
  text: string
  clarity: number | null
  unclear_words: string[]
  words_per_minute: number | null
}

/** What the learner said: a recording, or in the Android app what the phone hears. */
export type Spoken = Blob | { heard: Promise<Transcript> }

/** Has what the learner said written down. */
export function transcribe(audio: Spoken): Promise<Transcript> {
  if ('heard' in audio) return audio.heard
  const form = new FormData()
  form.append('file', audio, 'speech.webm')
  return api<Transcript>('/transcribe', { method: 'POST', body: form })
}
