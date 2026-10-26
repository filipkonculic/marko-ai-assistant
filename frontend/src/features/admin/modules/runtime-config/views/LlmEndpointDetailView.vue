<script setup lang="ts">
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AdminLoadingState from '../../../components/AdminLoadingState.vue'
import LlmEndpointForm from '../components/LlmEndpointForm.vue'
import { useLlmEndpointDetail } from '../composables/useLlmEndpointDetail'
import { endpointStatus } from '../llmEndpointStatus'

const {
  endpoint,
  form,
  loading,
  saving,
  checking,
  loadError,
  formError,
  formSuccess,
  checkError,
  statusLabel,
  load,
  save,
  check,
} = useLlmEndpointDetail()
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
        <div class="flex items-center gap-3">
          <p class="text-code-sm tracking-wide text-secondary uppercase">
            LLM endpoint #{{ endpoint.id }}
          </p>
          <span
            :class="endpointStatus[endpoint.last_check_status].className"
            class="size-2 rounded-full"
            :aria-label="endpointStatus[endpoint.last_check_status].label"
            :title="endpointStatus[endpoint.last_check_status].label"
          />
        </div>
        <h1 class="mt-2 font-editorial text-headline-lg text-primary">{{ endpoint.name }}</h1>
        <p class="mt-2 max-w-reading text-body-md text-secondary">Uredite postavke endpointa.</p>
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
            class="mt-4 rounded-control bg-error-container p-3 text-body-md text-on-error-container [overflow-wrap:anywhere]"
          >
            {{ endpoint.last_check_error }}
          </p>
          <p
            v-if="checkError"
            role="alert"
            class="mt-4 text-body-md text-error [overflow-wrap:anywhere]"
          >
            {{ checkError }}
          </p>
        </section>
      </div>
    </template>
  </div>
</template>
