import { defineStore } from 'pinia'
import { api } from '../api'
import { siteLocale } from '../share'
import type { OtherApp } from '../types'

/** The other apps of the SOS series, described in the learner's language. */
export const useOtherAppsStore = defineStore('otherApps', {
  state: () => ({
    apps: [] as OtherApp[],
    // The language they are wanted in; a reply that comes after it was changed is dropped.
    language: '',
  }),
  actions: {
    /** Without the list (offline, for one) there is nothing to show, and nothing the learner has to do. */
    async load(language: string) {
      this.language = language
      let apps: OtherApp[] = []
      try {
        apps = await api<OtherApp[]>(`/other-apps?locale=${siteLocale(language)}`)
      } catch {
        // Left empty.
      }
      if (this.language === language) this.apps = apps
    },
  },
})
