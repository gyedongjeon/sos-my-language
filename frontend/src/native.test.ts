import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

type Sent = { id: number; method?: string; path?: string; body?: string | null; listen?: object; speak?: object }

// The port the Android app gives its pages, answering as the test says.
function androidApp(answer: (message: Sent) => object) {
  const sent: Sent[] = []
  const port = {
    onmessage: null as ((event: { data: string }) => void) | null,
    postMessage(text: string) {
      const message = JSON.parse(text) as Sent
      sent.push(message)
      queueMicrotask(() => port.onmessage?.({ data: JSON.stringify({ id: message.id, ...answer(message) }) }))
    },
  }
  vi.stubGlobal('window', { sosNative: port })
  return sent
}

beforeEach(() => vi.resetModules())
afterEach(() => vi.unstubAllGlobals())

describe('in the Android app', () => {
  it('asks the app instead of a server', async () => {
    const sent = androidApp(() => ({ status: 201, body: '{"title":"News"}' }))
    const fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
    const { api } = await import('./api')
    expect(await api('/topics', { method: 'POST', json: { title: 'News' } })).toEqual({ title: 'News' })
    expect(sent[0]).toMatchObject({ method: 'POST', path: '/api/topics', body: '{"title":"News"}' })
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('gives each request its own answer', async () => {
    androidApp((message) => ({ status: 200, body: JSON.stringify(message.path) }))
    const { api } = await import('./api')
    expect(await Promise.all([api('/words'), api('/topics')])).toEqual(['/api/words', '/api/topics'])
  })

  it("throws the app's message when a request fails", async () => {
    androidApp(() => ({ status: 502, body: '{"detail":"Topic not found"}' }))
    const { api } = await import('./api')
    await expect(api('/topics')).rejects.toThrow('Topic not found')
  })

  it('returns nothing for 204 No Content', async () => {
    androidApp(() => ({ status: 204, body: '' }))
    const { api } = await import('./api')
    expect(await api('/topics/1', { method: 'DELETE' })).toBeUndefined()
  })
})

describe('speaking and listening in the Android app', () => {
  it('reads a text aloud in the language practised and waits for its end', async () => {
    const sent = androidApp(() => ({ status: 204, body: '' }))
    const { speakNative } = await import('./native')
    await speakNative('Hallo', 'de-DE')
    expect(sent[0]).toMatchObject({ speak: { text: 'Hallo', locale: 'de-DE' } })
  })

  it('says when the phone has no voice for the language', async () => {
    androidApp(() => ({ status: 501, body: '' }))
    const { NativeProblem, speakNative } = await import('./native')
    const failure = await speakNative('Hallo', 'de-DE').catch((e) => e)
    expect(failure).toBeInstanceOf(NativeProblem)
    expect(failure.status).toBe(501)
  })

  it('gives what was heard, without how clearly it was said', async () => {
    const sent = androidApp((m) => (m.listen ? { status: 204, body: '' } : { status: 200, body: '{"text":"Guten Tag"}' }))
    const { listen, heard } = await import('./native')
    await listen('de-DE')
    expect(await heard()).toEqual({ text: 'Guten Tag', clarity: null, unclear_words: [], words_per_minute: null })
    expect(sent[0]).toMatchObject({ listen: { locale: 'de-DE' } })
    expect(sent[1]).toMatchObject({ heard: true })
  })

  it('is refused as a browser refuses when the microphone may not be used', async () => {
    androidApp(() => ({ status: 403, body: '' }))
    const { listen } = await import('./native')
    await expect(listen('de-DE')).rejects.toMatchObject({ name: 'NotAllowedError' })
  })
})

describe('in a browser', () => {
  it('knows it is not the Android app', async () => {
    vi.stubGlobal('window', {})
    const { isNative } = await import('./native')
    expect(isNative()).toBe(false)
  })
})
