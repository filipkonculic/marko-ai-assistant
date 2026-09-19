<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'

withDefaults(defineProps<{ panelClass?: string }>(), { panelClass: 'w-full' })

const details = ref<HTMLDetailsElement | null>(null)

function close(restoreFocus = false) {
  if (!details.value?.open) return
  details.value.open = false
  if (restoreFocus) details.value.querySelector('summary')?.focus()
}

function onPointerDown(event: PointerEvent) {
  if (event.target instanceof Node && !details.value?.contains(event.target)) close()
}

function onFocusOut(event: FocusEvent) {
  if (event.relatedTarget instanceof Node && !details.value?.contains(event.relatedTarget)) close()
}

function onKeyDown(event: KeyboardEvent) {
  if (event.key === 'Escape' && details.value?.open) {
    event.preventDefault()
    event.stopPropagation()
    close(true)
  }
}

onMounted(() => document.addEventListener('pointerdown', onPointerDown))
onUnmounted(() => document.removeEventListener('pointerdown', onPointerDown))
</script>

<template>
  <details ref="details" class="group relative" @keydown="onKeyDown" @focusout="onFocusOut">
    <summary
      class="flex min-h-11 cursor-pointer list-none items-center rounded-control text-secondary hover:bg-interactive-hover [&::-webkit-details-marker]:hidden"
    >
      <slot name="trigger" />
    </summary>
    <div
      :class="panelClass"
      class="absolute bottom-full left-0 z-20 mb-2 rounded-card border border-border-subtle bg-surface p-1.5 shadow-paper"
    >
      <slot :close="() => close(true)" />
    </div>
  </details>
</template>
