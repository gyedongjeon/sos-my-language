<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { onBack } from '../back'
import { useSpeech } from '../composables/useSpeech'
import { t } from '../i18n'
import { useLookupStore } from '../stores/lookup'
import { wordPlace } from '../wordPlace'
import MarkedText from './MarkedText.vue'
import MorseSignal from './MorseSignal.vue'

// The explanation of the word the learner tapped, next to the word.
const lookup = useLookupStore()
const route = useRoute()
const speech = useSpeech()
const box = ref<HTMLElement | null>(null)

const headword = computed(() => lookup.found?.phrase || lookup.found?.lemma || lookup.tapped?.word || '')
const place = computed(() =>
  lookup.tapped ? wordPlace(lookup.tapped.at, { width: window.innerWidth, height: window.innerHeight }) : null,
)

function close() {
  speech.stop()
  lookup.close()
}

// Closed by tapping anywhere else (another word opens its own), by Escape, and by scrolling the
// page or turning the phone, which would leave it away from its word.
function away(event: PointerEvent) {
  const on = event.target as Element | null
  if (box.value?.contains(on) || on?.closest('[data-lookup]')) return
  if (lookup.tapped) close()
}
function key(event: KeyboardEvent) {
  if (event.key === 'Escape' && lookup.tapped) close()
}
function scrolled(event: Event) {
  // A long explanation is scrolled inside of it.
  if (box.value?.contains(event.target as Node)) return
  if (lookup.tapped) close()
}
let width = window.innerWidth
function resized() {
  if (window.innerWidth === width) return
  width = window.innerWidth
  if (lookup.tapped) close()
}
let removeBack = () => {}
onMounted(() => {
  removeBack = onBack(() => {
    if (!lookup.tapped) return false
    close()
    return true
  })
  document.addEventListener('pointerdown', away)
  document.addEventListener('keydown', key)
  window.addEventListener('scroll', scrolled, true)
  window.addEventListener('resize', resized)
})
onBeforeUnmount(() => {
  removeBack()
  document.removeEventListener('pointerdown', away)
  document.removeEventListener('keydown', key)
  window.removeEventListener('scroll', scrolled, true)
  window.removeEventListener('resize', resized)
})
watch(() => route.fullPath, close)
</script>

<template>
  <div
    v-if="lookup.tapped"
    ref="box"
    role="dialog"
    :aria-label="t('lookup.dialog')"
    class="word card card-border fixed z-50 bg-base-100 text-base-content shadow-lg"
    :class="place?.kind"
    :style="place?.style"
  >
    <div class="card-body min-h-0 gap-1 overflow-y-auto overscroll-contain p-4 text-sm">
      <div class="flex items-start gap-2">
        <p class="text-lg font-semibold leading-snug">{{ headword }}</p>
        <button v-if="lookup.found" class="btn btn-ghost btn-xs pointer-coarse:btn-sm" @click="speech.speak(headword)">{{ t('common.hearIt') }}</button>
        <button class="btn btn-ghost btn-xs btn-square pointer-coarse:btn-sm" :aria-label="t('common.close')" @click="close">✕</button>
      </div>
      <p v-if="lookup.loading" class="flex items-center gap-2 text-base-content/60">
        <MorseSignal animated /> {{ t('lookup.looking') }}
      </p>
      <div v-else-if="lookup.error" role="alert" class="explained alert alert-error alert-soft p-2">
        {{ lookup.error }}
        <button class="btn btn-xs pointer-coarse:btn-sm" @click="lookup.lookUp(lookup.tapped.word, lookup.tapped.sentence, lookup.tapped.at, lookup.tapped.piece, lookup.tapped.line)">
          {{ t('common.tryAgain') }}
        </button>
      </div>
      <template v-else-if="lookup.found">
        <div class="explained grid gap-1 overscroll-contain">
          <p v-if="lookup.found.pronunciation || lookup.found.forms" class="text-base-content/60">
            <span v-if="lookup.found.pronunciation">/{{ lookup.found.pronunciation }}/</span>
            <span v-if="lookup.found.pronunciation && lookup.found.forms"> · </span>
            <span v-if="lookup.found.forms">{{ lookup.found.forms }}</span>
          </p>
          <p v-if="lookup.found.phrase && lookup.found.phrase !== lookup.found.lemma" class="text-base-content/60">
            {{ lookup.found.word }} · {{ lookup.found.lemma }}
          </p>
          <p v-if="lookup.found.part_of_speech" class="text-base-content/60">{{ lookup.found.part_of_speech }}</p>
          <p class="font-medium">{{ lookup.found.meaning }}</p>
          <MarkedText
            v-if="lookup.found.translation"
            tag="p"
            class="text-base-content/70"
            :text="lookup.found.translation"
            :part="lookup.found.in_translation"
          />
        </div>
        <div class="card-actions mt-1">
          <!-- Pressed again, a saved word is taken off the list. -->
          <button
            class="btn btn-xs pointer-coarse:btn-md pointer-coarse:btn-block"
            :class="lookup.found.saved === null ? 'btn-primary' : 'btn-soft btn-primary'"
            :aria-pressed="lookup.found.saved !== null"
            :disabled="lookup.saving"
            @click="lookup.toggleSaved()"
          >
            {{ lookup.found.saved === null ? t('lookup.save') : `✓ ${t('lookup.saved')}` }}
          </button>
        </div>
        <p v-if="lookup.saveError" role="alert" class="text-error">{{ lookup.saveError }}</p>
      </template>
    </div>
  </div>
</template>

<style scoped>
/* On a phone a sheet along an edge, or held sideways a panel along a side (see wordPlace.ts). */
.word.bottom,
.word.top {
  left: 0;
  right: 0;
}
.word.bottom {
  bottom: 0;
  border-radius: 1rem 1rem 0 0;
}
.word.top {
  top: 0;
  border-radius: 0 0 1rem 1rem;
}
.word.left,
.word.right {
  top: 0;
  bottom: 0;
  width: 45%;
  border-radius: 0;
}
.word.left {
  left: 0;
}
.word.right {
  right: 0;
}
/* The explanation gives way, so that the buttons under it stay in reach. */
.word .card-body > * {
  flex-shrink: 0;
}
.word .card-body > .explained {
  flex-shrink: 1;
  min-height: 3.5rem;
  overflow-y: auto;
}
</style>
