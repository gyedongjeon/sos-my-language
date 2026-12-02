import { LANGUAGES } from './stores/settings'

const SITE = 'https://sosmy.app'
// The site names the Chinese pages by their script.
const SITE_CODES: Record<string, string> = { 'Simplified Chinese': 'zh-hans', 'Traditional Chinese': 'zh-hant' }

/** What the site calls a language, by the name the learner's language is saved under. */
export const siteLocale = (language: string): string =>
  SITE_CODES[language] ?? LANGUAGES.find((l) => l.name === language)?.codes[0] ?? 'en'

/** An address of the site with where the visit comes from, for its analytics: the app, never who uses it. */
export function tagged(address: string, campaign: string): string {
  const url = new URL(address)
  url.searchParams.set('utm_source', 'sos-my-language')
  url.searchParams.set('utm_medium', 'referral') // a channel GA4 knows
  url.searchParams.set('utm_campaign', campaign)
  return url.href
}

/** The app's page on the site in a language. */
export function shareAddress(language: string): string {
  const code = siteLocale(language)
  return code === 'en' ? `${SITE}/language/` : `${SITE}/${code}/language/`
}

export const shareLink = (language: string): string => tagged(shareAddress(language), 'app_share')
