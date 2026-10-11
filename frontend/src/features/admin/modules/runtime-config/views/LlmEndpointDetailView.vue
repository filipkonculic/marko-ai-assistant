<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import { errorMessage } from '../../../../../services/http'
import AdminLoadingState from '../../../components/AdminLoadingState.vue'
import LlmEndpointForm from '../components/LlmEndpointForm.vue'
import { checkLlmEndpoint, getLlmEndpoint, updateLlmEndpoint } from '../services/runtimeConfig'
import type { LlmEndpoint, LlmEndpointPayload } from '../types'

const route = useRoute()
const router = useRouter()
const endpointId = computed(() => Number(route.params.endpointId))
const endpoint = ref<LlmEndpoint | null>(null)
const form = ref<LlmEndpointPayload & { api_key: string }>(emptyForm())
const loading = ref(true)
const saving = ref(false)
const checking = ref(false)
const loadError = ref('')
const formError = ref('')
const formSuccess = ref('')
const checkError = ref('')

const statusLabel = computed(() => {
  if (endpoint.value?.last_check_status === 'available') return 'Dostupan'
  if (endpoint.value?.last_check_status === 'unavailable') return 'Nedostupan'
  return 'Nije provjeren'
})

function emptyForm(): LlmEndpointPayload & { api_key: string } {
  return { name: '', base_url: '', api_key: '', is_active: true }
}
function setForm(value: LlmEndpoint) {
  form.value = {
    name: value.name,
    base_url: value.base_url,
    api_key: '',
    is_active: value.is_active,
  }
}
async function load() {
  if (!Number.isInteger(endpointId.value) || endpointId.value < 1) {
    await router.replace({ name: 'admin-llm-endpoints' })
    return
  }
  loading.value = true
  loadError.value = ''
  try {
    endpoint.value = await getLlmEndpoint(endpointId.value)
    setForm(endpoint.value)
  } catch (error) {
    loadError.value = errorMessage(error)
  } finally {
    loading.value = false
  }
}
async function save() {
  if (!form.value.name || !form.value.base_url || saving.value) return
  saving.value = true
  formError.value = ''
  formSuccess.value = ''
  try {
    const payload: LlmEndpointPayload = {
      name: form.value.name,
      base_url: form.value.base_url,
      is_active: form.value.is_active,
      ...(form.value.api_key ? { api_key: form.value.api_key } : {}),
    }
    endpoint.value = await updateLlmEndpoint(endpointId.value, payload)
    setForm(endpoint.value)
    formSuccess.value = 'Izmjene su sačuvane.'
  } catch (error) {
    formError.value = errorMessage(error)
  } finally {
    saving.value = false
  }
}
async function check() {
  if (checking.value) return
  checking.value = true
  checkError.value = ''
  try {
    await checkLlmEndpoint(endpointId.value)
    endpoint.value = await getLlmEndpoint(endpointId.value)
  } catch (error) {
    checkError.value = errorMessage(error)
  } finally {
    checking.value = false
  }
}
onMounted(load)
</script>

<template>
  <div>
    <RouterLink
      :to="{ name: 'admin-llm-endpoints' }"
      class="inline-flex min-h-10 items-center gap-2 text-label-md text-secondary hover:text-primary"
      ><AppIcon name="arrow-left" class="size-[18px]" /> Svi LLM endpointi</RouterLink
    >
    <AdminLoadingState v-if="loading" label="Učitavanje endpointa…" />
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
    <template v-else-if="endpoint">
      <header class="mt-4 border-b border-border-subtle pb-7">
        <div class="flex flex-wrap items-center gap-3">
          <p class="text-code-sm tracking-wide text-secondary uppercase">
            LLM endpoint #{{ endpoint.id }}
          </p>
          <span
            :class="endpoint.is_active ? 'bg-emerald-600' : 'bg-secondary-fixed-dim'"
            class="size-2 rounded-full"
            :title="endpoint.is_active ? 'Aktivan endpoint' : 'Neaktivan endpoint'"
          />
        </div>
        <h1 class="mt-2 font-editorial text-headline-lg text-primary">{{ endpoint.name }}</h1>
        <p class="mt-2 max-w-reading text-body-md text-secondary">
          Uredite postavke endpointa.
        </p>
      </header>
      <div class="mt-7 grid items-start gap-6 xl:grid-cols-[minmax(0,5fr)_minmax(22rem,3fr)]">
        <section
          aria-labelledby="endpoint-settings-title"
          class="rounded-card border border-border-subtle bg-surface p-6 shadow-paper sm:p-7"
        >
          <h2 id="endpoint-settings-title" class="text-headline-sm text-primary">
            Podaci i pristup
          </h2>
          <p class="mt-1 text-body-md text-secondary">
            Ažurirajte vezu i pristup servisu jezičkog modela.
          </p>
          <form class="mt-6" @submit.prevent="save">
            <LlmEndpointForm v-model="form" editing :disabled="saving" />
            <p v-if="formError" role="alert" class="mt-5 text-body-md text-error">
              {{ formError }}
            </p>
            <p v-if="formSuccess" role="status" class="mt-5 text-body-md text-emerald-800">
              {{ formSuccess }}
            </p>
            <div class="mt-7 flex justify-end">
              <button
                type="submit"
                :disabled="saving || !form.name || !form.base_url"
                class="inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:opacity-60"
              >
                <span
                  v-if="saving"
                  class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
                />{{ saving ? 'Čuvanje…' : 'Sačuvaj izmjene' }}
              </button>
            </div>
          </form>
        </section>
        <section
          aria-labelledby="endpoint-check-title"
          class="rounded-card border border-border-subtle bg-surface p-6 shadow-paper sm:p-7"
        >
          <div class="flex items-center justify-between gap-4">
            <div>
              <h2 id="endpoint-check-title" class="text-headline-sm text-primary">Dostupnost</h2>
              <p class="mt-1 text-body-md text-secondary">
                Provjerite vezu sa servisom jezičkog modela.
              </p>
            </div>
            <button
              type="button"
              :disabled="checking"
              aria-label="Provjeri dostupnost endpointa"
              title="Provjeri dostupnost endpointa"
              class="inline-flex size-9 shrink-0 items-center justify-center rounded-control text-secondary hover:bg-surface-subtle hover:text-primary disabled:opacity-60"
              @click="check"
            >
              <AppIcon name="refresh" class="size-[18px]" :class="{ 'animate-spin': checking }" />
            </button>
          </div>
          <p class="mt-6 text-label-md text-primary">{{ statusLabel }}</p>
          <p class="mt-1 text-code-sm text-secondary">
            {{
              endpoint.last_checked_at
                ? new Date(endpoint.last_checked_at).toLocaleString('sr-Latn-BA')
                : 'Provjera još nije pokrenuta.'
            }}
          </p>
          <p
            v-if="endpoint.last_check_error"
            class="mt-4 rounded-control bg-error-container p-3 text-body-md text-on-error-container"
          >
            {{ endpoint.last_check_error }}
          </p>
          <p v-if="checkError" role="alert" class="mt-4 text-body-md text-error">
            {{ checkError }}
          </p>
        </section>
      </div>
    </template>
  </div>
</template>
