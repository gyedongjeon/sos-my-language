// The Android app that shows the pages. There is no server there: the pages hand their requests
// to the app over a port it gives only to them (`sosNative` in android/), and the app answers. It
// also listens and speaks for them, with what Android has for that.
import type { Transcript } from './transcribe'

interface Port {
  postMessage(message: string): void
  onmessage: ((event: { data: string }) => void) | null
}

interface Answer {
  status: number
  body: string
}

declare global {
  interface Window {
    sosNative?: Port
    sosBack?: () => boolean
  }
}

/** Whether the pages are shown by the Android app. */
export const isNative = (): boolean => typeof window !== 'undefined' && !!window.sosNative

const waiting = new Map<number, (answer: Answer) => void>()
let lastId = 0

function send(message: object): Promise<Answer> {
  const port = window.sosNative!
  port.onmessage = ({ data }) => {
    const { id, ...answer } = JSON.parse(data) as Answer & { id: number }
    waiting.get(id)?.(answer)
    waiting.delete(id)
  }
  const id = ++lastId
  return new Promise((resolve) => {
    waiting.set(id, resolve)
    port.postMessage(JSON.stringify({ id, ...message }))
  })
}

/** Makes a request of the pages to the app, as `fetch` makes one to the server. */
export async function nativeFetch(path: string, init: RequestInit): Promise<Response> {
  const { status, body } = await send({ method: init.method ?? 'GET', path, body: init.body ?? null })
  return new Response(status === 204 ? null : body, { status })
}

/** What the phone could not do: 403 not allowed, 501 not for this language or not at all, 503 not now. */
export class NativeProblem extends Error {
  constructor(public status: number) {
    super(`Android ${status}`)
    // Named as a browser names a microphone that may not be used.
    this.name = status === 403 ? 'NotAllowedError' : 'NativeProblem'
  }
}

async function ask(message: object): Promise<string> {
  const { status, body } = await send(message)
  if (status >= 400) throw new NativeProblem(status)
  return body
}

/** Reads a text aloud; resolves when it is over or was stopped. */
export async function speakNative(text: string, locale: string): Promise<void> {
  await ask({ speak: { text, locale } })
}

export const stopSpeakingNative = (): void => void send({ silence: true })

/** Opens the settings of the phone where voices are added. */
export const openVoiceSettings = (): void => void send({ voices: true })

/** Starts listening to the learner; resolves once the phone does. */
export async function listen(locale: string): Promise<void> {
  await ask({ listen: { locale } })
}

/** Stops listening and gives what was heard. */
export async function heard(): Promise<Transcript> {
  const { text } = JSON.parse(await ask({ heard: true })) as { text: string }
  // Android does not say how clearly each word was spoken.
  return { text, clarity: null, unclear_words: [], words_per_minute: null }
}

/** Stops listening, and drops what was heard. */
export const stopListening = (): void => void send({ deaf: true })
