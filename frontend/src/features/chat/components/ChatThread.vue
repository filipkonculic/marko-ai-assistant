<script setup lang="ts">
import AppLogo from '../../../components/ui/AppLogo.vue'
import { exampleConversation } from '../data/exampleConversation'
</script>

<template>
  <section class="py-8 sm:py-10">
    <ol aria-label="Poruke u razgovoru" class="space-y-8">
      <li v-for="message in exampleConversation.messages" :key="message.id">
        <article
          v-if="message.role === 'user'"
          class="ml-auto max-w-[85%] rounded-2xl bg-surface-subtle px-5 py-4"
        >
          <h2 class="mb-2 text-label-md text-secondary">Vi</h2>
          <p class="whitespace-pre-line text-body-md text-primary">{{ message.text }}</p>
        </article>
        <article v-else class="flex items-start gap-3 sm:gap-4">
          <AppLogo variant="headset" class="mt-0.5 size-7 shrink-0" />
          <div class="min-w-0 flex-1">
            <h2 class="mb-2 text-label-md text-primary">Dane</h2>
            <p class="whitespace-pre-line text-body-md leading-7 text-primary">
              {{ message.text }}
            </p>
          </div>
        </article>
      </li>
    </ol>
  </section>
</template>
