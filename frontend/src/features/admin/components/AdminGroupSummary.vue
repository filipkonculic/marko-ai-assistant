<script setup lang="ts">
import { computed, onUnmounted, ref } from 'vue'
import type { Group } from '../modules/groups/types'

const props = defineProps<{ groups: Group[]; emptyLabel: string }>()
const trigger = ref<HTMLElement | null>(null)
const visible = ref(false)
const position = ref({ top: 0, left: 0 })
let showTimer: number | undefined

const summary = computed(() => {
  if (!props.groups.length) return props.emptyLabel
  const names = props.groups.slice(0, 2).map((group) => group.name).join(', ')
  return props.groups.length > 2 ? `${names} +${props.groups.length - 2}` : names
})

function show() {
  if (props.groups.length <= 2) return
  window.clearTimeout(showTimer)
  showTimer = window.setTimeout(() => {
    const bounds = trigger.value?.getBoundingClientRect()
    if (!bounds) return
    position.value = { top: bounds.bottom + 8, left: bounds.left }
    visible.value = true
  }, 250)
}

function hide() {
  window.clearTimeout(showTimer)
  visible.value = false
}

onUnmounted(() => window.clearTimeout(showTimer))
</script>

<template>
  <span
    ref="trigger"
    :tabindex="groups.length > 2 ? 0 : undefined"
    class="inline-block"
    @mouseenter="show"
    @mouseleave="hide"
    @focus="show"
    @blur="hide"
  >
    {{ summary }}
  </span>
  <Teleport to="body">
    <div
      v-if="visible && groups.length > 2"
      role="tooltip"
      :style="{ top: `${position.top}px`, left: `${position.left}px` }"
      class="pointer-events-none fixed z-50 min-w-44 rounded-card border border-border-subtle bg-surface p-3 text-code-sm text-secondary shadow-paper"
    >
      <span
        v-for="group in groups"
        :key="group.id"
        class="block whitespace-nowrap not-last:mb-2"
      >
        {{ group.name }}
      </span>
    </div>
  </Teleport>
</template>
