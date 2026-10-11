<script setup lang="ts">
import { computed } from 'vue'
import AppDropdown from '../../../components/ui/AppDropdown.vue'
import AppIcon from '../../../components/ui/AppIcon.vue'
import { functionalityIcon } from '../sources'
import type { ChatFunctionality, ChatSource } from '../types'

const source = defineModel<ChatSource>({ required: true })
const props = defineProps<{ functionalities: ChatFunctionality[] }>()
const selected = computed(
  () =>
    props.functionalities.find((item) => item.code === source.value) ?? props.functionalities[0],
)
</script>

<template>
  <AppDropdown class="w-60 max-w-full">
    <template #trigger>
      <span
        class="flex min-h-11 w-full min-w-0 items-center gap-3 rounded-control bg-transparent px-1 group-hover:bg-interactive-hover group-open:bg-interactive-hover"
      >
        <AppIcon :name="functionalityIcon(selected?.code ?? '')" class="size-[18px] shrink-0" />
        <span class="sr-only">Izvor: </span>
        <span class="truncate text-[13px] leading-[18px] font-normal text-secondary">{{
          selected?.name ?? 'Nema aktivnih funkcionalnosti'
        }}</span>
        <AppIcon
          name="chevron-down"
          class="ml-auto size-4 shrink-0 transition-transform group-open:rotate-180"
        />
      </span>
    </template>
    <template #default="{ close }">
      <fieldset>
        <label
          v-for="item in functionalities"
          :key="item.code"
          :class="
            source === item.code
              ? 'bg-interactive-hover text-primary'
              : 'text-secondary hover:bg-interactive-hover hover:text-primary'
          "
          class="relative flex min-h-11 w-full cursor-pointer items-center gap-3 rounded-control px-3 text-[13px] leading-[18px] font-normal has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-primary-container"
        >
          <input
            v-model="source"
            type="radio"
            name="chat-source"
            :value="item.code"
            class="sr-only"
            @click="close"
          />
          <AppIcon :name="functionalityIcon(item.code)" class="size-[18px] shrink-0" />
          <span class="truncate">{{ item.name }}</span>
          <AppIcon v-if="source === item.code" name="check" class="ml-auto size-4" />
        </label>
      </fieldset>
    </template>
  </AppDropdown>
</template>
