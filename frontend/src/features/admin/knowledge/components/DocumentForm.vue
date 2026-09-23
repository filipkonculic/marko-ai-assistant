<script setup lang="ts">
import type { Group } from '../../groups/types'
import type { DocumentPayload } from '../types'

withDefaults(defineProps<{ groups: Group[]; idPrefix?: string; disabled?: boolean }>(), {
  idPrefix: 'document',
  disabled: false,
})

const model = defineModel<DocumentPayload>({ required: true })
</script>

<template>
  <div class="space-y-6">
    <div>
      <label :for="`${idPrefix}-title`" class="mb-2 block text-label-md text-primary">Naziv</label>
      <input
        :id="`${idPrefix}-title`"
        v-model.trim="model.title"
        :disabled="disabled"
        required
        maxlength="255"
        class="w-full rounded-control border border-border-subtle bg-surface-container-lowest px-4 py-2.5 text-body-md text-primary focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
      />
    </div>

    <div>
      <label :for="`${idPrefix}-description`" class="mb-2 block text-label-md text-primary">
        Opis <span class="font-normal text-secondary">(opciono)</span>
      </label>
      <textarea
        :id="`${idPrefix}-description`"
        v-model.trim="model.description"
        :disabled="disabled"
        rows="4"
        class="w-full resize-y rounded-control border border-border-subtle bg-surface-container-lowest px-4 py-3 text-body-md text-primary focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
      />
    </div>

    <fieldset>
      <legend class="text-label-md text-primary">Dozvoljene grupe</legend>
      <p class="mt-1 text-body-md text-secondary">
        Dokument je dostupan korisniku koji pripada najmanje jednoj izabranoj grupi.
      </p>
      <div v-if="groups.length" class="mt-3 grid gap-2 sm:grid-cols-2">
        <label
          v-for="group in groups"
          :key="group.id"
          class="flex min-h-11 items-center gap-3 rounded-control border border-border-subtle bg-surface px-3 text-body-md text-primary hover:border-border-prominent"
        >
          <input
            v-model="model.allowed_group_ids"
            type="checkbox"
            :value="group.id"
            :disabled="disabled"
            class="size-4 accent-primary"
          />
          {{ group.name }}
        </label>
      </div>
      <p v-else class="mt-3 rounded-control bg-surface-subtle p-3 text-body-md text-secondary">
        Nema dostupnih korisničkih grupa.
      </p>
      <p
        v-if="model.allowed_group_ids.length === 0"
        class="mt-3 rounded-control bg-secondary-container p-3 text-body-md text-primary"
      >
        Bez izabrane grupe dokument će biti dostupan samo administratorima.
      </p>
    </fieldset>

    <fieldset>
      <legend class="sr-only">Status dokumenta</legend>
      <div class="flex items-center justify-between gap-5">
        <div>
          <p class="text-label-md text-primary">Status dokumenta</p>
          <p class="mt-1 text-body-md text-secondary">
            {{
              model.is_active
                ? 'Dokument se koristi pri generisanju odgovora.'
                : 'Dokument je isključen iz generisanja odgovora.'
            }}
          </p>
        </div>
        <label class="relative inline-flex shrink-0 items-center">
          <span class="sr-only">Aktivan dokument</span>
          <input
            v-model="model.is_active"
            type="checkbox"
            :disabled="disabled"
            class="peer sr-only"
          />
          <span
            class="h-6 w-11 rounded-full border border-border-prominent bg-surface-subtle transition-colors peer-checked:border-primary-container peer-checked:bg-primary-container peer-disabled:opacity-60 peer-focus-visible:outline-2 peer-focus-visible:outline-offset-4 peer-focus-visible:outline-primary-container after:absolute after:top-1 after:left-1 after:size-4 after:rounded-full after:bg-secondary after:transition-transform peer-checked:after:translate-x-5 peer-checked:after:bg-on-primary"
          />
        </label>
      </div>
    </fieldset>
  </div>
</template>
