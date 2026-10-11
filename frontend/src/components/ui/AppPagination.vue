<script setup lang="ts">
import AppIcon from './AppIcon.vue'

defineProps<{
  pageCount: number
  rangeStart: number
  rangeEnd: number
  total: number
}>()
const page = defineModel<number>('page', { required: true })
</script>

<template>
  <nav
    aria-label="Paginacija"
    class="flex flex-col gap-2 border-t border-border-subtle px-5 py-1 text-code-sm text-secondary sm:flex-row sm:items-center sm:justify-between"
  >
    <p>{{ rangeStart }}–{{ rangeEnd }} od {{ total }}</p>
    <div class="flex items-center justify-end gap-2">
      <button
        type="button"
        :disabled="page === 1"
        aria-label="Prethodna stranica"
        class="inline-flex size-8 items-center justify-center rounded-control text-secondary hover:bg-interactive-hover hover:text-primary disabled:cursor-not-allowed disabled:opacity-40"
        @click="page -= 1"
      >
        <AppIcon name="arrow-left" class="size-[18px]" />
      </button>
      <span class="min-w-16 text-center">
        {{ page }} od {{ pageCount }}
      </span>
      <button
        type="button"
        :disabled="page === pageCount"
        aria-label="Sljedeća stranica"
        class="inline-flex size-8 items-center justify-center rounded-control text-secondary hover:bg-interactive-hover hover:text-primary disabled:cursor-not-allowed disabled:opacity-40"
        @click="page += 1"
      >
        <AppIcon name="arrow" class="size-[18px]" />
      </button>
    </div>
  </nav>
</template>
