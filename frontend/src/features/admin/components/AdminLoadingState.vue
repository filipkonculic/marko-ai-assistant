<script setup lang="ts">
withDefaults(defineProps<{ label?: string }>(), { label: 'Učitavanje…' })
</script>

<template>
  <div role="status" class="py-16 text-center text-body-md text-secondary">
    <span
      class="mx-auto mb-3 block size-6 animate-spin rounded-full border-2 border-border-prominent border-t-primary"
    />
    {{ label }}
  </div>
</template>
