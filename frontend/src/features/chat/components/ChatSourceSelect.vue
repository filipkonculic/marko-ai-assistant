<script setup lang="ts">
import { computed } from 'vue'
import AppDropdown from '../../../components/ui/AppDropdown.vue'
import AppIcon from '../../../components/ui/AppIcon.vue'
import type { ChatSource } from '../types'

const source = defineModel<ChatSource>({ required: true })
const sources = [
  { value: 'documents', label: 'Pretraga dokumenata', icon: 'book', available: true },
  { value: 'email', label: 'Email', icon: 'mail', available: false },
  { value: 'calendar', label: 'Kalendar', icon: 'calendar', available: false },
  { value: 'jira', label: 'Jira', icon: 'jira', available: false },
  { value: 'slack', label: 'Slack', icon: 'slack', available: false },
] as const
const selected = computed(() => sources.find((item) => item.value === source.value) ?? sources[0])
</script>

<template>
  <AppDropdown class="w-fit max-w-full" panel-class="w-60 max-w-[calc(100vw-4rem)]">
    <template #trigger>
      <span
        class="flex min-w-0 items-center gap-2 rounded-full bg-surface-subtle px-3 py-2 text-code-sm"
      >
        <AppIcon :name="selected.icon" class="size-4 shrink-0" />
        <span class="sr-only">Izvor: </span>
        <span class="truncate">{{ selected.label }}</span>
        <AppIcon
          name="chevron-down"
          class="ml-auto size-4 shrink-0 transition-transform group-open:rotate-180"
        />
      </span>
    </template>
    <template #default="{ close }">
      <fieldset>
        <label
          v-for="item in sources"
          :key="item.value"
          :class="
            item.available
              ? 'cursor-pointer hover:bg-interactive-hover'
              : 'cursor-not-allowed opacity-45'
          "
          class="relative flex min-h-11 items-center gap-3 rounded-control px-3 text-label-md text-secondary has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-primary-container has-[:checked]:bg-surface-subtle has-[:checked]:text-primary"
        >
          <input
            v-model="source"
            type="radio"
            name="chat-source"
            :value="item.value"
            :disabled="!item.available"
            class="sr-only"
            @click="close"
          />
          <AppIcon :name="item.icon" class="size-[18px] shrink-0" />
          {{ item.label }}
          <span v-if="!item.available" class="ml-auto text-code-sm"></span>
          <AppIcon v-else-if="source === item.value" name="check" class="ml-auto size-4" />
        </label>
      </fieldset>
    </template>
  </AppDropdown>
</template>
