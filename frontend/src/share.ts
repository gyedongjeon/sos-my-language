import { LANGUAGES } from './stores/settings'

const SITE = 'https://sosmy.app'
// The site names the Chinese pages by their script.
const SITE_CODES: Record<string, string> = { 'Simplified Chinese': 'zh-hans', 'Traditional Chinese': 'zh-hant' }

/** The app's page on the site in a language, by the name the learner's language is saved under. */
export function shareAddress(language: string): string {
  const code = SITE_CODES[language] ?? LANGUAGES.find((l) => l.name === language)?.codes[0] ?? 'en'
  return code === 'en' ? `${SITE}/language/` : `${SITE}/${code}/language/`
}

/** The address with where the visit comes from, for the site's analytics: the app, never who shared it. */
export function shareLink(language: string): string {
  const url = new URL(shareAddress(language))
  url.searchParams.set('utm_source', 'sos-my-language')
  url.searchParams.set('utm_medium', 'referral') // a channel GA4 knows
  url.searchParams.set('utm_campaign', 'app_share')
  return url.href
}
