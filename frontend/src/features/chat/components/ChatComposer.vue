<script setup lang="ts">
import { onMounted, onUnmounted, ref, watch } from 'vue'
import AppIcon from '../../../components/ui/AppIcon.vue'
import ChatSourceSelect from './ChatSourceSelect.vue'
import type { ChatSource } from '../types'

const draft = defineModel<string>({ required: true })
const source = defineModel<ChatSource>('source', { required: true })
const input = ref<HTMLTextAreaElement | null>(null)
let observer: ResizeObserver | undefined
let previousWidth = 0

function resize() {
  if (!input.value) return
  input.value.style.height = 'auto'
  input.value.style.height = `${Math.min(input.value.scrollHeight, 180)}px`
}

watch(draft, resize, { flush: 'post' })
onMounted(() => {
  resize()
  observer = new ResizeObserver(([entry]) => {
    if (entry && entry.contentRect.width !== previousWidth) {
      previousWidth = entry.contentRect.width
      resize()
    }
  })
  if (input.value) observer.observe(input.value)
})
onUnmounted(() => observer?.disconnect())
defineExpose({ focus: () => input.value?.focus() })
</script>

<template>
  <form aria-label="Novo pitanje" class="w-full" @submit.prevent>
    <div
      class="rounded-2xl border border-border-prominent bg-surface-container-lowest p-3 shadow-paper focus-within:border-primary-container sm:rounded-3xl sm:p-4"
    >
      <label for="chat-question" class="sr-only">Vaše pitanje</label>
      <textarea
        id="chat-question"
        ref="input"
        v-model="draft"
        rows="1"
        maxlength="8000"
        placeholder="Postavite pitanje…"
        class="block min-h-6 w-full resize-none bg-transparent text-base leading-relaxed text-primary outline-none placeholder:text-secondary focus-visible:outline-none"
      />
      <div class="mt-2 flex items-center justify-between gap-3">
        <ChatSourceSelect v-model="source" />
        <button
          type="submit"
          disabled
          aria-label="Pošalji pitanje (uskoro dostupno)"
          class="flex size-11 shrink-0 items-center justify-center rounded-full bg-primary-container text-on-primary disabled:cursor-not-allowed disabled:opacity-40"
        >
          <AppIcon name="arrow-up" class="size-5" />
        </button>
      </div>
    </div>
  </form>
</template>
