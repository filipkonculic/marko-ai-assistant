<script setup lang="ts">
import AppIcon from '../../../components/ui/AppIcon.vue'

defineProps<{
  icon: 'search' | 'settings' | 'database' | 'open-book' | 'thumb-up'
  title: string
  description: string
}>()
</script>

<template>
  <div class="rounded-card border border-dashed border-border-prominent p-12 text-center">
    <AppIcon :name="icon" class="mx-auto size-8 text-secondary" />
    <h2 class="mt-4 text-headline-sm text-primary">{{ title }}</h2>
    <p class="mt-2 text-body-md text-secondary">{{ description }}</p>
    <slot />
  </div>
</template>
