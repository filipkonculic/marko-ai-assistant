<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import { errorMessage } from '../../../../../services/http'
import { functionalityIcon } from '../../../../chat/sources'
import AdminEmptyState from '../../../components/AdminEmptyState.vue'
import AdminLoadingState from '../../../components/AdminLoadingState.vue'
import { listFunctionalities } from '../services/runtimeConfig'
import type { Functionality } from '../types'

const functionalities = ref<Functionality[]>([])
const loading = ref(true)
const loadError = ref('')
const search = ref('')
const filteredFunctionalities = computed(() => {
  const query = search.value.trim().toLocaleLowerCase('sr-Latn')
  return query
    ? functionalities.value.filter((item) =>
        [item.name, item.code, item.description]
          .join(' ')
          .toLocaleLowerCase('sr-Latn')
          .includes(query),
      )
    : functionalities.value
})

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    functionalities.value = await listFunctionalities()
  } catch (error) {
    loadError.value = errorMessage(error)
  } finally {
    loading.value = false
  }
}
onMounted(load)
</script>

<template>
  <div>
    <header class="border-b border-border-subtle pb-7">
      <h1 class="font-editorial text-headline-lg text-primary">Funkcionalnosti</h1>
      <p class="mt-2 max-w-reading text-body-md text-secondary">
        Upravljajte funkcionalnostima, njihovim konfiguracijama i bazama znanja.
      </p>
    </header>
    <section aria-label="Pregled funkcionalnosti" class="mt-7">
      <label v-if="functionalities.length" class="relative block"
        ><span class="sr-only">Pretraži funkcionalnosti</span
        ><AppIcon
          name="search"
          class="pointer-events-none absolute top-1/2 left-3 size-[18px] -translate-y-1/2 text-secondary" /><input
          v-model="search"
          type="search"
          placeholder="Pretraži po nazivu"
          class="min-h-11 w-full rounded-control border border-border-subtle bg-surface pr-4 pl-10 text-body-md text-primary focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none"
      /></label>
      <AdminLoadingState v-if="loading" label="Učitavanje funkcionalnosti…" />
      <div
        v-else-if="loadError"
        role="alert"
        class="mt-6 rounded-card bg-error-container p-5 text-body-md text-on-error-container"
      >
        <p>{{ loadError }}</p>
        <button type="button" class="mt-3 text-label-md underline" @click="load">
          Pokušaj ponovo
        </button>
      </div>
      <div
        v-else-if="filteredFunctionalities.length"
        class="mt-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-3"
      >
        <component
          v-for="item in filteredFunctionalities"
          :key="item.code"
          :is="item.is_active ? RouterLink : 'div'"
          :to="
            item.is_active
              ? {
                  name: 'admin-functionality-configurations',
                  params: { functionalityCode: item.code },
                }
              : undefined
          "
          :aria-disabled="item.is_active ? undefined : true"
          :class="
            item.is_active
              ? 'group hover:border-border-prominent hover:bg-interactive-hover'
              : 'opacity-60'
          "
          class="rounded-card border border-border-subtle bg-surface p-6 shadow-paper"
        >
          <div class="flex items-start justify-between gap-4">
            <span
              class="flex size-11 shrink-0 items-center justify-center rounded-full border border-border-subtle bg-surface-subtle text-secondary"
              ><AppIcon :name="functionalityIcon(item.code)" class="size-6" /></span
            ><span
              :class="item.is_active ? 'bg-emerald-600' : 'bg-secondary-fixed-dim'"
              class="mt-2 size-2 rounded-full"
              :aria-label="item.is_active ? 'Aktivna funkcionalnost' : 'Neaktivna funkcionalnost'"
              :title="item.is_active ? 'Aktivna funkcionalnost' : 'Neaktivna funkcionalnost'"
            />
          </div>
          <h2 class="mt-5 text-headline-sm text-primary">{{ item.name }}</h2>
          <p class="mt-2 line-clamp-3 min-h-18 text-body-md text-secondary">
            {{ item.description || 'Opis funkcionalnosti nije unesen.' }}
          </p>
          <div v-if="item.is_active" class="mt-5 flex justify-end text-secondary">
            <AppIcon
              name="arrow"
              class="size-[18px] transition-transform group-hover:translate-x-0.5"
            />
          </div>
        </component>
      </div>
      <AdminEmptyState
        v-else
        class="mt-6"
        :icon="functionalities.length ? 'search' : 'settings'"
        :title="functionalities.length ? 'Nema rezultata' : 'Nema funkcionalnosti'"
        :description="
          functionalities.length
            ? 'Promijenite pojam pretrage.'
            : 'Funkcionalnosti se registruju kroz backend.'
        "
      />
    </section>
  </div>
</template>
