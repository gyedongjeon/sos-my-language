import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { api } from '../api'
import { useOtherAppsStore } from './otherApps'

vi.mock('../api', () => ({ api: vi.fn() }))

const app = (name: string) => ({ slug: 'feed', name, tagline: '', summary: '', url: '', icon: null, platforms: [] })

describe('the other apps', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.mocked(api).mockReset()
  })

  it("are asked for in the learner's language, as the site names it", async () => {
    vi.mocked(api).mockResolvedValue([app('Feed')])
    const store = useOtherAppsStore()
    await store.load('Traditional Chinese')
    expect(api).toHaveBeenCalledWith('/other-apps?locale=zh-hant')
    expect(store.apps.map((a) => a.name)).toEqual(['Feed'])
  })

  it('are none when the list cannot be loaded', async () => {
    vi.mocked(api).mockRejectedValue(new Error('offline'))
    const store = useOtherAppsStore()
    store.apps = [app('Feed')]
    await store.load('Korean')
    expect(store.apps).toEqual([])
  })

  it('stay in the language chosen last when an earlier list comes late', async () => {
    let late = (_: unknown) => {}
    vi.mocked(api).mockReturnValueOnce(new Promise((resolve) => (late = resolve)))
    vi.mocked(api).mockResolvedValueOnce([app('피드')])
    const store = useOtherAppsStore()
    const first = store.load('English')
    await store.load('Korean')
    late([app('Feed')])
    await first
    expect(store.apps.map((a) => a.name)).toEqual(['피드'])
  })
})
