<script setup lang="ts">
import { computed } from 'vue'
import type { DocumentVersionStatus } from '../types'

const props = defineProps<{ status: DocumentVersionStatus }>()

const labels: Record<DocumentVersionStatus, string> = {
  pending: 'Čeka obradu',
  processing: 'Obrada u toku',
  ready: 'Spremna',
  failed: 'Obrada nije uspjela',
}

const classes: Record<DocumentVersionStatus, string> = {
  pending: 'bg-secondary-container text-primary',
  processing: 'bg-secondary-container text-primary',
  ready: 'bg-emerald-50 text-emerald-800 border-emerald-200',
  failed: 'bg-error-container text-on-error-container border-error/15',
}

const label = computed(() => labels[props.status])
const color = computed(() => classes[props.status])
</script>

<template>
  <span
    :class="color"
    class="inline-flex items-center rounded-full border border-transparent px-2.5 py-1 text-code-sm"
  >
    {{ label }}
  </span>
</template>
