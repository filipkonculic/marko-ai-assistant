<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AppPagination from '../../../../../components/ui/AppPagination.vue'
import { usePagination } from '../../../../../composables/usePagination'
import { errorMessage } from '../../../../../services/http'
import AdminEmptyState from '../../../components/AdminEmptyState.vue'
import AdminLoadingState from '../../../components/AdminLoadingState.vue'
import LlmEndpointForm from '../components/LlmEndpointForm.vue'
import { checkLlmEndpoint, createLlmEndpoint, listLlmEndpoints } from '../services/runtimeConfig'
import type { LlmEndpoint, LlmEndpointPayload } from '../types'

const endpoints = ref<LlmEndpoint[]>([])
const loading = ref(true)
const busyId = ref<number | null>(null)
const error = ref('')
const dialog = ref<HTMLDialogElement | null>(null)
const form = ref<LlmEndpointPayload & { api_key: string }>(emptyForm())
const search = ref('')
const filteredEndpoints = computed(() => {
  const query = search.value.trim().toLocaleLowerCase('sr-Latn')
  return query
    ? endpoints.value.filter((endpoint) =>
        [endpoint.name, endpoint.base_url].join(' ').toLocaleLowerCase('sr-Latn').includes(query),
      )
    : endpoints.value
})
const pagination = usePagination(filteredEndpoints)
watch(search, pagination.resetPage)

const endpointStatus = {
  available: { label: 'Dostupan endpoint', className: 'bg-emerald-600' },
  unavailable: { label: 'Nedostupan endpoint', className: 'bg-error' },
  unknown: { label: 'Endpoint nije provjeren', className: 'bg-secondary-fixed-dim' },
} as const

function emptyForm(): LlmEndpointPayload & { api_key: string } {
  return { name: '', base_url: '', api_key: '', is_active: true }
}
async function load() {
  loading.value = true
  error.value = ''
  try {
    endpoints.value = await listLlmEndpoints()
  } catch (loadError) {
    error.value = errorMessage(loadError)
  } finally {
    loading.value = false
  }
}
function openCreate() {
  form.value = emptyForm()
  dialog.value?.showModal()
}
function closeDialog() {
  if (busyId.value === null) dialog.value?.close()
}
async function save() {
  if (!form.value.name || !form.value.base_url || busyId.value !== null) return
  busyId.value = 0
  error.value = ''
  try {
    const payload: LlmEndpointPayload = {
      name: form.value.name,
      base_url: form.value.base_url,
      is_active: form.value.is_active,
      ...(form.value.api_key ? { api_key: form.value.api_key } : {}),
    }
    await createLlmEndpoint(payload)
    dialog.value?.close()
    await load()
  } catch (saveError) {
    error.value = errorMessage(saveError)
  } finally {
    busyId.value = null
  }
}
async function check(endpoint: LlmEndpoint) {
  busyId.value = endpoint.id
  error.value = ''
  try {
    await checkLlmEndpoint(endpoint.id)
    await load()
  } catch (checkError) {
    error.value = errorMessage(checkError)
  } finally {
    busyId.value = null
  }
}
onMounted(load)
</script>

<template>
  <div>
    <header
      class="flex flex-col gap-5 border-b border-border-subtle pb-7 sm:flex-row sm:items-end sm:justify-between"
    >
      <div>
        <h1 class="font-editorial text-headline-lg text-primary">LLM endpointi</h1>
        <p class="mt-2 max-w-reading text-body-md text-secondary">
          Upravljajte vezama prema servisima jezičkih modela.
        </p>
      </div>
      <button
        type="button"
        class="inline-flex min-h-11 shrink-0 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover"
        @click="openCreate"
      >
        <AppIcon name="plus" class="size-[18px]" /> Novi endpoint
      </button>
    </header>
    <section aria-label="Pregled LLM endpointa" class="mt-7">
      <div class="grid gap-4 sm:grid-cols-3">
        <div class="rounded-card border border-border-subtle bg-surface p-5 shadow-paper">
          <p class="text-label-md text-secondary">Ukupno endpointa</p>
          <p class="mt-2 font-editorial text-headline-lg text-primary">{{ endpoints.length }}</p>
          <p class="mt-1 text-code-sm text-secondary">‎</p>
        </div>
        <div class="rounded-card border border-border-subtle bg-surface p-5 shadow-paper">
          <p class="text-label-md text-secondary">Aktivni endpointi</p>
          <p class="mt-2 font-editorial text-headline-lg text-primary">
            {{ endpoints.filter((item) => item.is_active).length }}
          </p>
        </div>
      </div>

      <label v-if="endpoints.length" class="relative mt-6 block">
        <span class="sr-only">Pretraži LLM endpointe</span>
        <AppIcon
          name="search"
          class="pointer-events-none absolute top-1/2 left-3 size-[18px] -translate-y-1/2 text-secondary"
        />
        <input
          v-model="search"
          type="search"
          placeholder="Pretraži po nazivu ili adresi"
          class="min-h-11 w-full rounded-control border border-border-subtle bg-surface pr-4 pl-10 text-body-md text-primary focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none"
        />
      </label>

      <div
        v-if="error"
        role="alert"
        class="mt-6 rounded-card bg-error-container p-5 text-body-md text-on-error-container"
      >
        {{ error }}
      </div>
      <AdminLoadingState v-if="loading" label="Učitavanje endpointa…" />
      <div
        v-else-if="filteredEndpoints.length"
        class="mt-6 overflow-hidden rounded-card border border-border-subtle bg-surface shadow-paper"
      >
        <div class="overflow-x-auto">
          <table class="w-full min-w-[760px] border-collapse text-left">
            <thead
              class="border-b border-border-subtle bg-surface-subtle text-code-sm text-secondary"
            >
              <tr>
                <th class="px-5 py-3 font-normal">Endpoint</th>
                <th class="px-5 py-3 font-normal">API ključ</th>
                <th class="px-5 py-3 font-normal">Posljednja provjera</th>
                <th class="px-5 py-3 text-center font-normal">
                  <span class="sr-only">Status</span>
                </th>
                <th class="px-5 py-3 font-normal"><span class="sr-only">Uredi</span></th>
              </tr>
            </thead>
            <tbody class="divide-y divide-border-subtle">
              <tr
                v-for="endpoint in pagination.paginatedItems.value"
                :key="endpoint.id"
                class="hover:bg-interactive-hover"
              >
                <td class="px-5 py-4">
                  <RouterLink
                    :to="{
                      name: 'admin-llm-endpoint-detail',
                      params: { endpointId: endpoint.id },
                    }"
                    class="flex items-center gap-3 text-left"
                  >
                    <span
                      class="flex size-9 shrink-0 items-center justify-center rounded-full border border-border-subtle bg-surface-subtle text-secondary"
                      ><AppIcon name="lm-studio" class="size-[18px]" /></span
                    ><span class="min-w-0"
                      ><span class="block text-label-md text-primary">{{ endpoint.name }}</span
                      ><span class="mt-0.5 block max-w-sm truncate text-code-sm text-secondary">{{
                        endpoint.base_url
                      }}</span></span
                    >
                  </RouterLink>
                </td>
                <td class="px-5 py-4 text-code-sm text-secondary">
                  {{ endpoint.has_api_key ? 'Postavljen' : 'Nije postavljen' }}
                </td>
                <td class="px-5 py-4 text-code-sm text-secondary">
                  {{
                    endpoint.last_checked_at
                      ? new Date(endpoint.last_checked_at).toLocaleString('sr-Latn-BA')
                      : 'Nije provjeren'
                  }}
                </td>
                <td class="px-5 py-4 text-center align-middle">
                  <span
                    :class="endpointStatus[endpoint.last_check_status].className"
                    class="mx-auto block size-2 rounded-full"
                    :aria-label="endpointStatus[endpoint.last_check_status].label"
                    :title="endpointStatus[endpoint.last_check_status].label"
                  />
                </td>
                <td class="px-5 py-4 text-right whitespace-nowrap">
                  <div class="inline-flex items-center gap-1">
                    <button
                      type="button"
                      :disabled="busyId !== null"
                      aria-label="Provjeri dostupnost endpointa"
                      title="Provjeri dostupnost endpointa"
                      class="inline-flex size-9 items-center justify-center rounded-control text-secondary hover:bg-surface-subtle hover:text-primary disabled:opacity-60"
                      @click="check(endpoint)"
                    >
                      <AppIcon
                        name="refresh"
                        class="size-[18px]"
                        :class="{ 'animate-spin': busyId === endpoint.id }"
                      />
                    </button>
                    <RouterLink
                      :to="{
                        name: 'admin-llm-endpoint-detail',
                        params: { endpointId: endpoint.id },
                      }"
                      :aria-label="`Otvori ${endpoint.name}`"
                      class="inline-flex size-9 items-center justify-center rounded-control text-secondary hover:bg-surface-subtle hover:text-primary"
                    >
                      <AppIcon name="arrow" class="size-[18px]" />
                    </RouterLink>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <AppPagination
          v-model:page="pagination.page.value"
          :page-count="pagination.pageCount.value"
          :range-start="pagination.rangeStart.value"
          :range-end="pagination.rangeEnd.value"
          :total="pagination.total.value"
        />
      </div>
      <AdminEmptyState
        v-else-if="!loading"
        :icon="endpoints.length ? 'search' : 'database'"
        :title="endpoints.length ? 'Nema rezultata' : 'Nema LLM endpointa'"
        :description="
          endpoints.length
            ? 'Promijenite pojam pretrage.'
            : 'Kreirajte prvi endpoint.'
        "
        class="mt-6"
      />
    </section>
    <dialog
      ref="dialog"
      aria-labelledby="create-endpoint-title"
      class="m-auto max-h-[90dvh] w-[calc(100%-2rem)] max-w-2xl overflow-y-auto rounded-card border border-border-prominent bg-surface p-0 text-on-surface shadow-paper backdrop:bg-primary/35"
      @click.self="closeDialog"
    >
      <form class="p-6 sm:p-8" @submit.prevent="save">
        <div class="flex items-start justify-between gap-4">
          <div>
            <h2 id="create-endpoint-title" class="font-editorial text-headline-lg text-primary">
              Novi endpoint
            </h2>
            <p class="mt-2 text-body-md text-secondary">
              Unesite podatke za povezivanje sa servisom jezičkog modela.
            </p>
          </div>
          <button
            type="button"
            aria-label="Zatvori"
            class="flex size-10 shrink-0 items-center justify-center rounded-control text-secondary hover:bg-interactive-hover"
            @click="closeDialog"
          >
            <AppIcon name="close" class="size-5" />
          </button>
        </div>
        <div class="mt-7">
          <LlmEndpointForm v-model="form" :disabled="busyId !== null" />
        </div>
        <div class="mt-7 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
          <button
            type="button"
            :disabled="busyId !== null"
            class="min-h-11 rounded-full border border-border-prominent px-5 text-label-md text-primary hover:bg-interactive-hover disabled:opacity-60"
            @click="closeDialog"
          >
            Otkaži</button
          ><button
            type="submit"
            :disabled="busyId !== null || !form.name || !form.base_url"
            class="min-h-11 rounded-full bg-primary-container px-5 text-label-md text-on-primary disabled:opacity-60"
          >
            Kreiraj endpoint
          </button>
        </div>
      </form>
    </dialog>
  </div>
</template>
