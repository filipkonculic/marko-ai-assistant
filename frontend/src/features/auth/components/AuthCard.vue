<script setup lang="ts">
defineProps<{ labelledBy: string }>()
</script>

<template>
  <section class="w-full max-w-login" :aria-labelledby="labelledBy">
    <div class="rounded-card border border-border-subtle bg-surface p-8 shadow-paper">
      <slot />
    </div>
    <div v-if="$slots.footer" class="mt-6 px-2 text-center text-body-md text-secondary">
      <slot name="footer" />
    </div>
  </section>
</template>
