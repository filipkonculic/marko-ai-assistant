<script setup lang="ts">
import { computed } from 'vue'
import AppDropdown from '../../../components/ui/AppDropdown.vue'
import AppIcon from '../../../components/ui/AppIcon.vue'
import type { ChatSource } from '../types'

const source = defineModel<ChatSource>({ required: true })
const sources = [
  { value: 'documents', label: 'Dokumenti kompanije', icon: 'book' },
  { value: 'email', label: 'Email', icon: 'mail' },
  { value: 'calendar', label: 'Kalendar', icon: 'calendar' },
  { value: 'jira', label: 'Jira', icon: 'jira' },
  { value: 'slack', label: 'Slack', icon: 'slack' },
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
          class="relative flex min-h-11 cursor-pointer items-center gap-3 rounded-control px-3 text-label-md text-secondary hover:bg-interactive-hover has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-primary-container has-[:checked]:bg-surface-subtle has-[:checked]:text-primary"
        >
          <input
            v-model="source"
            type="radio"
            name="chat-source"
            :value="item.value"
            class="sr-only"
            @click="close"
          />
          <AppIcon :name="item.icon" class="size-[18px] shrink-0" />
          {{ item.label }}
          <AppIcon v-if="source === item.value" name="check" class="ml-auto size-4" />
        </label>
      </fieldset>
    </template>
  </AppDropdown>
</template>
