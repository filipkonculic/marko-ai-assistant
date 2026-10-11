<script setup lang="ts">
import { onMounted, onUnmounted, ref, watch } from 'vue'
import AppIcon from '../../../components/ui/AppIcon.vue'
import ChatSourceSelect from './ChatSourceSelect.vue'
import type { ChatFunctionality, ChatSource } from '../types'

const draft = defineModel<string>({ required: true })
const source = defineModel<ChatSource>('source', { required: true })
const props = defineProps<{ busy?: boolean; functionalities: ChatFunctionality[] }>()
const emit = defineEmits<{ submit: [] }>()
const input = ref<HTMLTextAreaElement | null>(null)
let observer: ResizeObserver | undefined
let previousWidth = 0

function resize() {
  if (!input.value) return
  input.value.style.height = 'auto'
  input.value.style.height = `${Math.min(input.value.scrollHeight, 180)}px`
}

function handleKeydown(event: KeyboardEvent) {
  if (event.key !== 'Enter' || event.shiftKey || event.isComposing) return
  event.preventDefault()
  if (draft.value.trim() && !props.busy && source.value) emit('submit')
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
  <form aria-label="Novo pitanje" class="w-full" @submit.prevent="$emit('submit')">
    <div
      class="rounded-2xl border border-border-subtle bg-surface-container-lowest p-3 shadow-paper transition-colors duration-75 focus-within:border-secondary/50 focus-within:ring-2 focus-within:ring-border-subtle sm:rounded-3xl sm:p-4"
    >
      <label for="chat-question" class="sr-only">Vaše pitanje</label>
      <textarea
        id="chat-question"
        ref="input"
        v-model="draft"
        rows="1"
        maxlength="8000"
        :disabled="busy"
        placeholder="Postavite pitanje…"
        class="block min-h-6 w-full resize-none bg-transparent pl-1 text-base leading-relaxed text-primary outline-none placeholder:text-secondary focus-visible:outline-none"
        @keydown="handleKeydown"
      />
      <div class="mt-2 flex items-center justify-between gap-2">
        <ChatSourceSelect v-model="source" :functionalities="functionalities" />
        <button
          type="submit"
          :disabled="busy || !draft.trim() || !source"
          :aria-busy="busy"
          aria-label="Pošalji pitanje"
          class="flex size-11 shrink-0 items-center justify-center rounded-full bg-primary-container text-on-primary disabled:cursor-not-allowed disabled:opacity-40"
        >
          <AppIcon name="arrow-up" class="size-5" />
        </button>
      </div>
    </div>
  </form>
</template>
