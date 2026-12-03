<script setup lang="ts">
import { t } from '../i18n'

// The links to the pages.
const LINKS = [
  { to: '/', text: 'nav.conversation' },
  { to: '/patterns', text: 'nav.patterns' },
  { to: '/videos', text: 'nav.videos' },
  { to: '/corrections', text: 'nav.corrections' },
  { to: '/words', text: 'nav.words' },
  { to: '/history', text: 'nav.history' },
  { to: '/settings', text: 'nav.settings' },
] as const
const ACTIVE = 'bg-primary text-primary-content hover:bg-primary'
</script>

<template>
  <ul class="menu menu-horizontal ml-auto gap-1 px-0">
    <li v-for="link in LINKS" :key="link.to">
      <RouterLink
        class="hover:bg-neutral-content/10"
        :to="link.to"
        :active-class="link.to === '/' ? '' : ACTIVE"
        :exact-active-class="ACTIVE"
        >{{ t(link.text) }}</RouterLink
      >
    </li>
  </ul>
</template>
