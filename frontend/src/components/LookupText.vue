<script setup lang="ts">
import { computed } from 'vue'
import { t } from '../i18n'
import { isLongPress } from '../press'
import { useLookupStore } from '../stores/lookup'
import { findWord, splitWords } from '../words'

// A sentence in the language being learned whose words the learner can tap to see what they mean.
// `mark` is a word of it shown in the accent color: the one saved from it. `line` is the id of the
// sentence when it is one of a saved video, which a word saved from it leads back to.
const props = defineProps<{ text: string; mark?: string; line?: number }>()
const lookup = useLookupStore()
const pieces = computed(() => splitWords(props.text))
const marked = computed(() => (props.mark ? findWord(pieces.value, props.mark) : -1))
// The tapped word, by its place among the pieces, while its explanation is open.
const tapped = computed(() => (lookup.tapped?.sentence === props.text ? lookup.tapped.piece : null))

function tap(event: MouseEvent, piece: number) {
  // A sentence may be inside something that reacts to a click itself.
  event.stopPropagation()
  if (tapped.value === piece) return lookup.close()
  const { left, right, top, bottom } = (event.currentTarget as HTMLElement).getBoundingClientRect()
  void lookup.lookUp(pieces.value[piece].text, props.text, { left, right, top, bottom }, piece, props.line)
}

// A finger held on a word looks it up as well: no click follows a long press.
function hold(event: MouseEvent, piece: number) {
  if (!isLongPress(event)) return
  event.preventDefault()
  tap(event, piece)
}
</script>

<template>
  <span
    ><template v-for="(piece, i) in pieces" :key="i"
      ><button
        v-if="piece.word"
        type="button"
        data-lookup
        class="cursor-pointer pointer-coarse:select-none rounded-sm decoration-current/30 decoration-dotted underline-offset-4 hover:bg-primary/15 hover:underline"
        :class="[tapped === i ? 'bg-primary/20' : '', marked === i ? 'font-semibold text-primary' : '']"
        :aria-label="t('lookup.word', { word: piece.text })"
        :aria-expanded="tapped === i"
        @click="tap($event, i)"
        @contextmenu="hold($event, i)"
        >{{ piece.text }}</button
      ><template v-else>{{ piece.text }}</template></template
    ></span
  >
</template>
