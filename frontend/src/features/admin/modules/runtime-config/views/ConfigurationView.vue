<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AppInput from '../../../../../components/ui/AppInput.vue'
import AppPagination from '../../../../../components/ui/AppPagination.vue'
import { usePagination } from '../../../../../composables/usePagination'
import { errorMessage } from '../../../../../services/http'
import AdminEmptyState from '../../../components/AdminEmptyState.vue'
import AdminLoadingState from '../../../components/AdminLoadingState.vue'
import { createProfile, listProfiles } from '../services/runtimeConfig'
import type { ConfigurationProfile, Functionality } from '../types'

const props = defineProps<{ functionality: Functionality }>()
const profiles = ref<ConfigurationProfile[]>([])
const loading = ref(true)
const loadError = ref('')
const search = ref('')
const createDialog = ref<HTMLDialogElement | null>(null)
const name = ref('')
const description = ref('')
const saving = ref(false)
const saveError = ref('')

const orderedProfiles = computed(() =>
  [...profiles.value].sort(
    (first, second) =>
      Number(second.id === props.functionality.active_profile_id) -
      Number(first.id === props.functionality.active_profile_id),
  ),
)

const filteredProfiles = computed(() => {
  const query = search.value.trim().toLocaleLowerCase('bs')
  if (!query) return orderedProfiles.value
  return orderedProfiles.value.filter(
    (profile) =>
      profile.name.toLocaleLowerCase('bs').includes(query) ||
      profile.description.toLocaleLowerCase('bs').includes(query),
  )
})
const pagination = usePagination(filteredProfiles)
watch(search, pagination.resetPage)
const dateFormatter = new Intl.DateTimeFormat('sr-Latn-BA', {
  day: '2-digit',
  month: 'short',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
})

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    profiles.value = await listProfiles(props.functionality.code)
  } catch (error) {
    loadError.value = errorMessage(error)
  } finally {
    loading.value = false
  }
}
function openCreateDialog() {
  name.value = ''
  description.value = ''
  saveError.value = ''
  createDialog.value?.showModal()
}
function closeCreateDialog() {
  if (!saving.value) createDialog.value?.close()
}
async function create() {
  if (!name.value.trim() || saving.value) return
  saving.value = true
  saveError.value = ''
  try {
    const profile = await createProfile(
      props.functionality.code,
      name.value.trim(),
      description.value.trim(),
    )
    profiles.value.push(profile)
    createDialog.value?.close()
  } catch (error) {
    saveError.value = errorMessage(error)
  } finally {
    saving.value = false
  }
}
watch(
  () => props.functionality.code,
  () => {
    pagination.resetPage()
    void load()
  },
)
onMounted(load)
</script>

<template>
  <div class="mt-7">
    <header class="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
      <div>
        <h2 class="font-editorial text-headline-lg text-primary">Konfiguracijski profili</h2>
        <p class="mt-2 max-w-reading text-body-md text-secondary">
          Upravljajte konfiguracijskim profilima i njihovim revizijama.
        </p>
      </div>
      <button
        type="button"
        class="inline-flex min-h-11 shrink-0 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover"
        @click="openCreateDialog"
      >
        <AppIcon name="plus" class="size-[18px]" /> Novi profil
      </button>
    </header>

    <label v-if="profiles.length" class="relative mt-6 block">
      <span class="sr-only">Pretraži konfiguracijske profile</span>
      <AppIcon
        name="search"
        class="pointer-events-none absolute top-1/2 left-3 size-[18px] -translate-y-1/2 text-secondary"
      />
      <input
        v-model="search"
        type="search"
        placeholder="Pretraži profile"
        class="min-h-11 w-full rounded-control border border-border-subtle bg-surface pr-4 pl-10 text-body-md text-primary focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none"
      />
    </label>

    <AdminLoadingState v-if="loading" class="mt-6" label="Učitavanje profila…" />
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
      v-else-if="filteredProfiles.length"
      class="mt-6 overflow-hidden rounded-card border border-border-subtle bg-surface shadow-paper"
    >
      <div class="overflow-x-auto">
        <table class="w-full min-w-[680px] border-collapse text-left">
          <thead
            class="border-b border-border-subtle bg-surface-subtle text-code-sm text-secondary"
          >
            <tr>
              <th class="px-5 py-3 font-normal">Profil</th>
              <th class="px-5 py-3 font-normal">Ažuriran</th>
              <th class="px-5 py-3 text-center font-normal"><span class="sr-only">Status</span></th>
              <th class="px-5 py-3 font-normal"><span class="sr-only">Akcije</span></th>
            </tr>
          </thead>
          <tbody class="divide-y divide-border-subtle">
            <tr
              v-for="profile in pagination.paginatedItems.value"
              :key="profile.id"
              class="group hover:bg-interactive-hover"
            >
              <td class="px-5 py-4">
                <RouterLink
                  :to="{
                    name: 'admin-functionality-configuration-profile',
                    params: { functionalityCode: functionality.code, profileId: profile.id },
                  }"
                  class="flex min-w-0 items-center gap-3"
                >
                  <span
                    class="flex size-9 shrink-0 items-center justify-center rounded-full border border-border-subtle bg-surface-subtle text-secondary"
                    ><AppIcon name="settings" class="size-[18px]"
                  /></span>
                  <span class="min-w-0">
                    <span class="block truncate text-label-md text-primary">{{
                      profile.name
                    }}</span>
                    <span class="mt-0.5 block max-w-md truncate text-code-sm text-secondary">{{
                      profile.description || 'Bez opisa'
                    }}</span>
                  </span>
                </RouterLink>
              </td>
              <td class="px-5 py-4 text-code-sm whitespace-nowrap text-secondary">
                {{ dateFormatter.format(new Date(profile.updated_at)) }}
              </td>
              <td class="px-5 py-4 text-center">
                <span
                  :class="
                    profile.id === functionality.active_profile_id
                      ? 'bg-emerald-600'
                      : 'bg-secondary-fixed-dim'
                  "
                  class="inline-block size-2 rounded-full"
                  :aria-label="
                    profile.id === functionality.active_profile_id
                      ? 'Aktivan profil'
                      : 'Neaktivan profil'
                  "
                  :title="
                    profile.id === functionality.active_profile_id
                      ? 'Aktivan profil'
                      : 'Neaktivan profil'
                  "
                />
              </td>
              <td class="px-5 py-4 text-right">
                <RouterLink
                  :to="{
                    name: 'admin-functionality-configuration-profile',
                    params: { functionalityCode: functionality.code, profileId: profile.id },
                  }"
                  :aria-label="`Otvori profil ${profile.name}`"
                  class="inline-flex size-9 items-center justify-center rounded-control text-secondary hover:bg-surface-subtle hover:text-primary"
                >
                  <AppIcon name="arrow" class="size-[18px] group-hover:translate-x-0.5" />
                </RouterLink>
              </td>
            </tr>
          </tbody>
        </table>
        <AppPagination
          v-model:page="pagination.page.value"
          :page-count="pagination.pageCount.value"
          :range-start="pagination.rangeStart.value"
          :range-end="pagination.rangeEnd.value"
          :total="pagination.total.value"
        />
      </div>
    </div>
    <AdminEmptyState
      v-else
      class="mt-6"
      icon="settings"
      :title="profiles.length ? 'Nema rezultata' : 'Nema konfiguracijskih profila'"
      :description="profiles.length ? 'Promijenite pretragu.' : 'Kreirajte prvi profil.'"
    />

    <dialog
      ref="createDialog"
      aria-labelledby="create-profile-title"
      class="m-auto max-h-[90dvh] w-[calc(100%-2rem)] max-w-2xl overflow-y-auto rounded-card border border-border-prominent bg-surface p-0 text-on-surface shadow-paper backdrop:bg-primary/35"
      @click.self="closeCreateDialog"
      @cancel.prevent="closeCreateDialog"
    >
      <form class="p-6 sm:p-8" @submit.prevent="create">
        <div class="flex items-start justify-between gap-4">
          <div>
            <h2 id="create-profile-title" class="font-editorial text-headline-lg text-primary">
              Novi profil
            </h2>
            <p class="mt-2 text-body-md text-secondary">
              Unesite podatke novog konfiguracijskog profila.
            </p>
          </div>
          <button
            type="button"
            aria-label="Zatvori"
            :disabled="saving"
            class="flex size-10 shrink-0 items-center justify-center rounded-control text-secondary hover:bg-interactive-hover disabled:opacity-60"
            @click="closeCreateDialog"
          >
            <AppIcon name="close" class="size-5" />
          </button>
        </div>
        <div class="mt-7 space-y-5">
          <AppInput
            id="profile-name"
            v-model.trim="name"
            label="Naziv"
            required
            :disabled="saving"
          />
          <label class="block text-label-md text-primary"
            >Opis <span class="font-normal text-secondary">(opciono)</span>
            <textarea
              v-model.trim="description"
              :disabled="saving"
              rows="3"
              class="mt-2 w-full resize-y rounded-control border border-border-subtle bg-surface-container-lowest px-4 py-3 text-body-md text-primary focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
            />
          </label>
        </div>
        <p v-if="saveError" role="alert" class="mt-5 text-body-md text-error">{{ saveError }}</p>
        <div class="mt-7 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
          <button
            type="button"
            :disabled="saving"
            class="min-h-11 rounded-full border border-border-prominent px-5 text-label-md text-primary hover:bg-interactive-hover disabled:opacity-60"
            @click="closeCreateDialog"
          >
            Otkaži
          </button>
          <button
            type="submit"
            :disabled="saving || !name.trim()"
            class="inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-wait disabled:opacity-60"
          >
            <span
              v-if="saving"
              class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
            />{{ saving ? 'Kreiranje…' : 'Kreiraj profil' }}
          </button>
        </div>
      </form>
    </dialog>
  </div>
</template>
