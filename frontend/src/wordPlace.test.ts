import { describe, expect, it } from 'vitest'
import { wordPlace } from './wordPlace'

const PHONE = { width: 412, height: 820 }
const word = (left: number, top: number) => ({ left, right: left + 80, top, bottom: top + 30 })

describe('on an upright phone', () => {
  it('is a sheet at the bottom, at most half as high as the screen', () => {
    expect(wordPlace(word(40, 100), PHONE)).toEqual({ kind: 'bottom', style: { maxHeight: '410px' } })
  })

  it('is a sheet at the top for a word low on the screen', () => {
    expect(wordPlace(word(40, 700), PHONE)).toEqual({ kind: 'top', style: { maxHeight: '410px' } })
  })

  it('never covers the word', () => {
    for (let top = 0; top <= 790; top += 10) {
      const { kind, style } = wordPlace(word(40, top), PHONE)
      const height = parseFloat(style.maxHeight!)
      expect(height).toBeGreaterThan(350)
      if (kind === 'bottom') expect(820 - height).toBeGreaterThanOrEqual(top + 30)
      else expect(height).toBeLessThanOrEqual(top)
    }
  })
})

describe('on a phone held sideways', () => {
  it('is a panel on the side the word is not on', () => {
    const screen = { width: 820, height: 380 }
    expect(wordPlace(word(40, 100), screen).kind).toBe('right')
    expect(wordPlace(word(700, 100), screen).kind).toBe('left')
  })
})

describe('in a window with room', () => {
  const window = { width: 990, height: 750 }

  it('is a card below the word', () => {
    const { kind, style } = wordPlace(word(40, 100), window)
    expect(kind).toBe('card')
    expect(style).toMatchObject({ left: '40px', top: '136px' })
  })

  it('is above a word with more room there', () => {
    expect(wordPlace(word(40, 600), window).style).toMatchObject({ bottom: '156px' })
  })

  it('stays inside the window', () => {
    expect(wordPlace(word(950, 100), window).style.left).toBe('686px')
    for (let top = 0; top <= 720; top += 10) {
      const { style } = wordPlace(word(40, top), window)
      const height = parseFloat(style.maxHeight!)
      const edge = parseFloat(style.top ?? style.bottom!)
      expect(edge + height).toBeLessThanOrEqual(750)
    }
  })
})
