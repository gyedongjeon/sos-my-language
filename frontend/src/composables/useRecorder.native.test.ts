import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const native = vi.hoisted(() => ({
  isNative: () => true,
  listen: vi.fn(async () => {}),
  heard: vi.fn(),
  stopListening: vi.fn(),
}))
vi.mock('../native', () => native)

import { transcribe } from '../transcribe'
import { useRecorder } from './useRecorder'

beforeEach(() => {
  setActivePinia(createPinia())
  vi.clearAllMocks()
})

describe('recording in the Android app', () => {
  it('has the phone listen, and what it heard needs no transcription', async () => {
    const text = { text: 'Hi', clarity: null, unclear_words: [], words_per_minute: null }
    native.heard.mockResolvedValue(text)
    const recorder = useRecorder()
    await recorder.start()
    expect(recorder.recording.value).toBe(true)
    const spoken = await recorder.stop()
    expect(recorder.recording.value).toBe(false)
    expect(await transcribe(spoken!)).toEqual(text)
  })

  it('reports a failure to hear where the transcription is awaited', async () => {
    native.heard.mockRejectedValue(new Error('No connection'))
    const recorder = useRecorder()
    await recorder.start()
    await expect(transcribe((await recorder.stop())!)).rejects.toThrow('No connection')
  })

  it('is not recording when it could not start', async () => {
    native.listen.mockRejectedValueOnce(new Error('x'))
    const recorder = useRecorder()
    await expect(recorder.start()).rejects.toThrow()
    expect(recorder.recording.value).toBe(false)
  })

  it('stops listening when the page is left', async () => {
    const recorder = useRecorder()
    await recorder.start()
    recorder.release()
    expect(native.stopListening).toHaveBeenCalled()
    expect(recorder.recording.value).toBe(false)
  })
})
