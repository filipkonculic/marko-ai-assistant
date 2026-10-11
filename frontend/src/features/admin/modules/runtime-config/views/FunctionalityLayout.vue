<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import { errorMessage } from '../../../../../services/http'
import AdminLoadingState from '../../../components/AdminLoadingState.vue'
import { getFunctionality } from '../services/runtimeConfig'
import type { Functionality } from '../types'

const route = useRoute()
const functionalityCode = computed(() => String(route.params.functionalityCode ?? ''))
const functionality = ref<Functionality | null>(null)
const loading = ref(true)
const loadError = ref('')

const tabs = [
  { label: 'Konfiguracija', routeName: 'admin-functionality-configurations' },
  { label: 'Baza znanja', routeName: 'admin-functionality-knowledge' },
]

function isActiveTab(routeName: string) {
  return route.name === routeName
}

async function fetchFunctionality() {
  functionality.value = await getFunctionality(functionalityCode.value)
}

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    await fetchFunctionality()
  } catch (error) {
    loadError.value = errorMessage(error)
  } finally {
    loading.value = false
  }
}

async function refresh() {
  loadError.value = ''
  try {
    await fetchFunctionality()
  } catch (error) {
    loadError.value = errorMessage(error)
  }
}

watch(functionalityCode, load)
onMounted(load)
</script>

<template>
  <div>
    <RouterLink
      :to="{ name: 'admin-functionalities' }"
      class="inline-flex min-h-10 items-center gap-2 text-label-md text-secondary hover:text-primary"
    >
      <AppIcon name="arrow-left" class="size-[18px]" />
      Sve funkcionalnosti
    </RouterLink>
    <AdminLoadingState v-if="loading" label="Učitavanje funkcionalnosti…" />
    <div
      v-else-if="loadError"
      role="alert"
      class="mt-5 rounded-card bg-error-container p-5 text-body-md text-on-error-container"
    >
      <p>{{ loadError }}</p>
      <button type="button" class="mt-3 text-label-md underline" @click="load">
        Pokušaj ponovo
      </button>
    </div>
    <template v-else-if="functionality">
      <header class="mt-4 border-b border-border-subtle pb-5">
        <div class="flex flex-wrap items-center gap-3">
          <p class="text-code-sm tracking-wide text-secondary uppercase">
            Funkcionalnost #{{ functionality.id }}
          </p>
          <span
            :class="functionality.is_active ? 'bg-emerald-600' : 'bg-secondary-fixed-dim'"
            class="size-2 rounded-full"
            :aria-label="
              functionality.is_active ? 'Aktivna funkcionalnost' : 'Neaktivna funkcionalnost'
            "
            :title="functionality.is_active ? 'Aktivna funkcionalnost' : 'Neaktivna funkcionalnost'"
          />
        </div>
        <h1 class="mt-2 font-editorial text-headline-lg text-primary">{{ functionality.name }}</h1>
        <p class="mt-2 max-w-reading text-body-md text-secondary">
          {{ functionality.description }}
        </p>
        <nav aria-label="Sekcije funkcionalnosti" class="mt-7 -mb-5 flex gap-6 overflow-x-auto">
          <RouterLink
            v-for="tab in tabs"
            :key="tab.routeName"
            :to="{ name: tab.routeName, params: { functionalityCode } }"
            :class="
              isActiveTab(tab.routeName)
                ? 'border-primary text-primary'
                : 'border-transparent text-secondary hover:text-primary'
            "
            class="shrink-0 border-b-2 px-1 pb-4 text-label-md"
            >{{ tab.label }}</RouterLink
          >
        </nav>
      </header>
      <RouterView :functionality="functionality" @refresh="refresh" />
    </template>
  </div>
</template>
