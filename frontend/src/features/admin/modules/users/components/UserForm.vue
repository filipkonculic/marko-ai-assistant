<script setup lang="ts">
import { watch } from 'vue'
import AppInput from '../../../../../components/ui/AppInput.vue'
import type { Group } from '../../groups/types'
import type { UserPayload } from '../types'

withDefaults(
  defineProps<{
    groups: Group[]
    disabled?: boolean
    lockAccessOptions?: boolean
    idPrefix?: string
  }>(),
  { disabled: false, lockAccessOptions: false, idPrefix: 'user' },
)

const model = defineModel<UserPayload>({ required: true })

watch(
  () => model.value.is_staff,
  (isStaff) => {
    if (isStaff) model.value.group_ids = []
  },
  { immediate: true },
)
</script>

<template>
  <div class="space-y-6">
    <div class="grid gap-5 sm:grid-cols-2">
      <AppInput
        :id="`${idPrefix}-username`"
        v-model.trim="model.username"
        label="Korisničko ime"
        required
        maxlength="150"
        :disabled="disabled"
      />
      <AppInput
        :id="`${idPrefix}-email`"
        v-model.trim="model.email"
        label="Email"
        type="email"
        required
        maxlength="254"
        :disabled="disabled"
      />
      <AppInput
        :id="`${idPrefix}-first-name`"
        v-model.trim="model.first_name"
        label="Ime"
        required
        maxlength="150"
        :disabled="disabled"
      />
      <AppInput
        :id="`${idPrefix}-last-name`"
        v-model.trim="model.last_name"
        label="Prezime"
        required
        maxlength="150"
        :disabled="disabled"
      />
    </div>

    <fieldset>
        <legend class="text-label-md text-primary">Korisničke grupe</legend>
        <p class="mt-1 text-body-md text-secondary">
          Grupe određuju kojim dokumentima korisnik može pristupiti.
        </p>
        <div v-if="groups.length" class="mt-3 grid gap-2 sm:grid-cols-2">
          <label
            v-for="group in groups"
            :key="group.id"
            :class="model.is_staff ? 'cursor-not-allowed opacity-60' : 'hover:border-border-prominent'"
            class="flex min-h-11 items-center gap-3 rounded-control border border-border-subtle bg-surface px-3 text-body-md text-primary"
          >
            <input
              v-model="model.group_ids"
              type="checkbox"
              :value="group.id"
              :disabled="disabled || model.is_staff"
              class="size-4 accent-primary"
            />
            {{ group.name }}
          </label>
        </div>
        <p v-else class="mt-3 rounded-control bg-surface-subtle p-3 text-body-md text-secondary">
          Nema dostupnih korisničkih grupa.
        </p>
    </fieldset>

    <div class="space-y-5">
        <div class="flex items-center justify-between gap-5">
          <span>
            <span class="block text-label-md text-primary">Aktivan nalog</span>
            <span class="mt-1 block text-body-md text-secondary">
              Neaktivan korisnik se ne može prijaviti.
            </span>
          </span>
          <label class="relative inline-flex shrink-0 items-center">
            <span class="sr-only">Aktivan nalog</span>
            <input
              v-model="model.is_active"
              type="checkbox"
              :disabled="disabled || lockAccessOptions"
              class="peer sr-only"
            />
            <span
              class="h-6 w-11 rounded-full border border-border-prominent bg-surface-subtle transition-colors peer-checked:border-primary-container peer-checked:bg-primary-container peer-disabled:opacity-60 peer-focus-visible:outline-2 peer-focus-visible:outline-offset-4 peer-focus-visible:outline-primary-container after:absolute after:top-1 after:left-1 after:size-4 after:rounded-full after:bg-secondary after:transition-transform peer-checked:after:translate-x-5 peer-checked:after:bg-on-primary"
            />
          </label>
        </div>
        <div class="flex items-center justify-between gap-5">
          <span>
            <span class="block text-label-md text-primary">Administrator</span>
            <span class="mt-1 block text-body-md text-secondary">
              Administrator može pristupiti svim administracionim modulima.
            </span>
          </span>
          <label class="relative inline-flex shrink-0 items-center">
            <span class="sr-only">Administrator</span>
            <input
              v-model="model.is_staff"
              type="checkbox"
              :disabled="disabled || lockAccessOptions"
              class="peer sr-only"
            />
            <span
              class="h-6 w-11 rounded-full border border-border-prominent bg-surface-subtle transition-colors peer-checked:border-primary-container peer-checked:bg-primary-container peer-disabled:opacity-60 peer-focus-visible:outline-2 peer-focus-visible:outline-offset-4 peer-focus-visible:outline-primary-container after:absolute after:top-1 after:left-1 after:size-4 after:rounded-full after:bg-secondary after:transition-transform peer-checked:after:translate-x-5 peer-checked:after:bg-on-primary"
            />
          </label>
        </div>
    </div>
  </div>
</template>
