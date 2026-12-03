import { describe, expect, it } from 'vitest'
import { isLongPress } from './press'

describe('isLongPress', () => {
  it('takes the menu asked for by a finger or a pen as a long press', () => {
    expect(isLongPress({ pointerType: 'touch' })).toBe(true)
    expect(isLongPress({ pointerType: 'pen' })).toBe(true)
  })

  it('leaves the menu of a mouse or the keyboard alone', () => {
    expect(isLongPress({ pointerType: 'mouse' })).toBe(false)
    expect(isLongPress({ pointerType: '' })).toBe(false)
    expect(isLongPress({})).toBe(false)
  })
})
