<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { onBack } from '../back'
import { t } from '../i18n'

// The links to the pages: in a row, or behind a button where there is no room for a row.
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
const route = useRoute()
const box = ref<HTMLElement | null>(null)
const button = ref<HTMLElement | null>(null)
const open = ref(false)

function close(): boolean {
  const was = open.value
  open.value = false
  return was
}

// Closed by choosing a page, by tapping anywhere else, by Escape, and by the phone's back button.
function away(event: Event) {
  if (!box.value?.contains(event.target as Node)) close()
}
function key(event: KeyboardEvent) {
  if (event.key === 'Escape' && close()) button.value?.focus()
}
let removeBack = () => {}
onMounted(() => {
  removeBack = onBack(close)
  document.addEventListener('pointerdown', away)
  document.addEventListener('focusin', away)
  document.addEventListener('keydown', key)
  // A tap on a video's frame is not seen here; the page only loses the focus to it.
  window.addEventListener('blur', close)
})
onBeforeUnmount(() => {
  removeBack()
  document.removeEventListener('pointerdown', away)
  document.removeEventListener('focusin', away)
  document.removeEventListener('keydown', key)
  window.removeEventListener('blur', close)
})
watch(() => route.fullPath, close)
</script>

<template>
  <div ref="box" class="relative ml-auto shrink-0">
    <button
      ref="button"
      type="button"
      class="btn btn-ghost btn-square text-neutral-content hover:bg-neutral-content/10 lg:hidden"
      :aria-label="t('nav.menu')"
      :aria-expanded="open"
      aria-controls="nav-links"
      @click="open = !open"
    >
      <svg class="size-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
        <path :d="open ? 'M6 6l12 12M18 6L6 18' : 'M4 6h16M4 12h16M4 18h16'" />
      </svg>
    </button>
    <ul
      id="nav-links"
      class="menu gap-1 max-lg:absolute max-lg:top-full max-lg:right-0 max-lg:z-40 max-lg:mt-2 max-lg:max-h-[calc(100dvh-5rem)] max-lg:w-56 max-lg:flex-nowrap max-lg:overflow-y-auto max-lg:rounded-box max-lg:border max-lg:border-neutral-content/30 max-lg:bg-neutral max-lg:text-base max-lg:shadow-lg lg:menu-horizontal lg:px-0"
      :class="open ? '' : 'max-lg:hidden'"
    >
      <li v-for="link in LINKS" :key="link.to">
        <RouterLink
          class="hover:bg-neutral-content/10 max-lg:py-2.5"
          :to="link.to"
          :active-class="link.to === '/' ? '' : ACTIVE"
          :exact-active-class="ACTIVE"
          @click="close"
          >{{ t(link.text) }}</RouterLink
        >
      </li>
    </ul>
  </div>
</template>
