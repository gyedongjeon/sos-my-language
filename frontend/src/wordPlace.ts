// Where the card of a word looked up is shown. It never covers the word and never leaves the
// screen; what does not fit is scrolled inside it.

/** The box of the word on the screen. */
interface Box {
  left: number
  right: number
  top: number
  bottom: number
}

export interface WordPlace {
  /** A card by the word, a sheet along the bottom or top, or a panel along a side. */
  kind: 'card' | 'bottom' | 'top' | 'left' | 'right'
  style: { left?: string; top?: string; bottom?: string; width?: string; maxHeight?: string }
}

const CARD_WIDTH = 288
const GUTTER = 16
const GAP = 6
// Room enough for a card with an explanation of the usual length.
const CARD_ROOM = 340
// A screen narrower or lower than this is a phone's, upright or held sideways.
const PHONE_WIDTH = 640
const PHONE_HEIGHT = 480

export function wordPlace(word: Box, screen: { width: number; height: number }): WordPlace {
  const below = screen.height - word.bottom - GAP
  const above = word.top - GAP
  if (screen.width < PHONE_WIDTH) {
    const low = below < above
    const room = low ? above : below
    return { kind: low ? 'top' : 'bottom', style: { maxHeight: `${Math.min(room, screen.height / 2)}px` } }
  }
  if (screen.height < PHONE_HEIGHT) {
    return { kind: (word.left + word.right) / 2 < screen.width / 2 ? 'right' : 'left', style: {} }
  }
  const style = {
    left: `${Math.max(GUTTER, Math.min(word.left, screen.width - CARD_WIDTH - GUTTER))}px`,
    width: `${CARD_WIDTH}px`,
  }
  return below >= Math.min(CARD_ROOM, above)
    ? { kind: 'card', style: { ...style, top: `${word.bottom + GAP}px`, maxHeight: `${below - GAP}px` } }
    : { kind: 'card', style: { ...style, bottom: `${screen.height - word.top + GAP}px`, maxHeight: `${above - GAP}px` } }
}
