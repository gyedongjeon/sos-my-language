import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { onBack } from './back'

beforeEach(() => vi.stubGlobal('window', {}))
afterEach(() => vi.unstubAllGlobals())

describe('onBack', () => {
  it('lets what is open take the back button of the phone', () => {
    const remove = onBack(() => true)
    expect(window.sosBack?.()).toBe(true)
    remove()
    expect(window.sosBack?.()).toBe(false)
  })

  it('asks the next one when one has nothing to close, and only until one has', () => {
    const first = vi.fn(() => true)
    const second = vi.fn(() => false)
    const third = vi.fn(() => true)
    const removes = [first, second, third].map(onBack)
    third.mockReturnValueOnce(false)
    expect(window.sosBack?.()).toBe(true)
    expect(second).toHaveBeenCalledOnce()
    expect(first).toHaveBeenCalledOnce()
    expect(window.sosBack?.()).toBe(true)
    expect(first).toHaveBeenCalledOnce()
    removes.forEach((remove) => remove())
  })
})
