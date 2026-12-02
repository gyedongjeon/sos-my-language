import { describe, expect, it } from 'vitest'
import { shareAddress, shareLink, tagged } from './share'
import { LANGUAGES } from './stores/settings'

describe('the link to share the app', () => {
  it('leads to the English page without a language in its path', () => {
    expect(shareAddress('English')).toBe('https://sosmy.app/language/')
  })

  it("leads to the page in the learner's language", () => {
    expect(shareAddress('Korean')).toBe('https://sosmy.app/ko/language/')
  })

  it('names the Chinese pages by their script', () => {
    expect(shareAddress('Simplified Chinese')).toBe('https://sosmy.app/zh-hans/language/')
    expect(shareAddress('Traditional Chinese')).toBe('https://sosmy.app/zh-hant/language/')
  })

  it('leads to the English page for a language the site does not have', () => {
    expect(shareAddress('Klingon')).toBe('https://sosmy.app/language/')
  })

  it('leads to a page of its own for every language', () => {
    expect(new Set(LANGUAGES.map((l) => shareAddress(l.name))).size).toBe(LANGUAGES.length)
  })

  it('says only that the visit came from the app', () => {
    const url = new URL(shareLink('Korean'))
    expect(url.origin + url.pathname).toBe(shareAddress('Korean'))
    expect(Object.fromEntries(url.searchParams)).toEqual({
      utm_source: 'sos-my-language',
      utm_medium: 'referral',
      utm_campaign: 'app_share',
    })
  })
})

describe('a link to another app', () => {
  it('keeps the address and says only that the visit came from the app', () => {
    expect(tagged('https://sosmy.app/ko/feed/', 'app_list')).toBe(
      'https://sosmy.app/ko/feed/?utm_source=sos-my-language&utm_medium=referral&utm_campaign=app_list',
    )
  })
})
