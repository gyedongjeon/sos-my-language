<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { t } from '../i18n'
import { useVideosStore } from '../stores/videos'
import { fileName, toMarkdown, transcript } from '../transcript'
import type { Video } from '../types'

// The sentences of a video, saved to a file or printed to be read on paper.
const props = defineProps<{ video: Video }>()

const videos = useVideosStore()
// The desktop app saves the PDF itself; in a browser the print dialog can.
const desktop = window.desktop
const failed = ref(false)
const times = ref(true)

// Only translations already on the page are exported: making them sends the subtitles to the
// LLM, which is asked for with the switch on the page, never by exporting.
const translated = computed(
  () => videos.translatedFor === props.video.id && Object.keys(videos.translations).length > 0,
)
const withTranslation = ref(videos.showTranslation)
watch(
  () => videos.showTranslation,
  (now) => (withTranslation.value = now),
)
const included = computed(() => translated.value && withTranslation.value)

const sheet = computed(() =>
  transcript(props.video, { times: times.value, translations: included.value ? videos.translations : null }),
)

function saveMarkdown() {
  const url = URL.createObjectURL(new Blob([toMarkdown(sheet.value)], { type: 'text/markdown;charset=utf-8' }))
  const link = document.createElement('a')
  link.href = url
  link.download = fileName(props.video.title, 'md')
  link.click()
  // The download reads the file after the click.
  setTimeout(() => URL.revokeObjectURL(url), 60_000)
}

async function savePdf() {
  failed.value = false
  try {
    await desktop?.savePdf(fileName(props.video.title, 'pdf'))
  } catch {
    failed.value = true
  }
}

function print() {
  window.print()
}
</script>

<template>
  <section class="mt-2 grid gap-2 rounded-box bg-base-100 p-3 text-sm" :aria-label="t('video.export')">
    <div class="flex flex-wrap items-center gap-x-4 gap-y-2">
      <label class="label cursor-pointer gap-2">
        <input v-model="times" type="checkbox" class="checkbox checkbox-sm" />
        {{ t('video.exportTimes') }}
      </label>
      <label class="label cursor-pointer gap-2">
        <input
          type="checkbox"
          class="checkbox checkbox-sm"
          :checked="included"
          :disabled="!translated"
          @change="withTranslation = ($event.target as HTMLInputElement).checked"
        />
        {{ t('video.translation') }}
      </label>
      <span v-if="!translated" class="text-base-content/60">{{ t('video.exportNeedsTranslation') }}</span>
      <span v-else-if="included && videos.untranslated" role="status" class="text-warning">
        {{ t('video.untranslated', { n: videos.untranslated }) }}
      </span>
    </div>
    <div class="flex flex-wrap gap-2">
      <button class="btn btn-sm" @click="saveMarkdown">{{ t('video.exportMarkdown') }}</button>
      <button v-if="desktop" class="btn btn-sm" @click="savePdf">{{ t('video.exportPdf') }}</button>
      <button class="btn btn-sm" @click="print">{{ t('video.exportPrint') }}</button>
    </div>
    <div v-if="failed" role="alert" class="alert alert-error alert-soft">{{ t('video.exportFailed') }}</div>

    <Teleport to="body">
      <article class="print-sheet">
        <header>
          <h1 :lang="video.language">{{ sheet.title }}</h1>
          <p>{{ sheet.url }}</p>
          <p v-if="sheet.about">{{ sheet.about }}</p>
        </header>
        <ol>
          <li v-for="row in sheet.rows" :key="row.id">
            <time v-if="row.time">{{ row.time }}</time>
            <div>
              <p :lang="video.language">{{ row.text }}</p>
              <p v-if="row.translation" class="translation">{{ row.translation }}</p>
            </div>
          </li>
        </ol>
      </article>
    </Teleport>
  </section>
</template>
