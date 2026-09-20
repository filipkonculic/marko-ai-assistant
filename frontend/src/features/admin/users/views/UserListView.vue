<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppIcon from '../../../../components/ui/AppIcon.vue'
import AppInput from '../../../../components/ui/AppInput.vue'
import { errorMessage } from '../../../../services/http'
import { listGroups } from '../../knowledge/services/knowledge'
import type { Group } from '../../knowledge/types'
import UserForm from '../components/UserForm.vue'
import { createUser, listUsers } from '../services/users'
import type { AdminUser, UserCreatePayload } from '../types'

const router = useRouter()
const users = ref<AdminUser[]>([])
const groups = ref<Group[]>([])
const loading = ref(true)
const saving = ref(false)
const loadError = ref('')
const saveError = ref('')
const search = ref('')
const status = ref<'all' | 'active' | 'inactive'>('all')
const createDialog = ref<HTMLDialogElement | null>(null)
const form = ref<UserCreatePayload>(emptyForm())

const filteredUsers = computed(() => {
  const query = search.value.trim().toLocaleLowerCase('sr-Latn')
  return users.value.filter((user) => {
    if (status.value === 'active' && !user.is_active) return false
    if (status.value === 'inactive' && user.is_active) return false
    if (!query) return true
    return [
      user.username,
      user.email,
      user.first_name,
      user.last_name,
      ...user.groups.map((group) => group.name),
    ]
      .join(' ')
      .toLocaleLowerCase('sr-Latn')
      .includes(query)
  })
})

const statusOptions = [
  { value: 'all', label: 'Svi' },
  { value: 'active', label: 'Aktivni' },
  { value: 'inactive', label: 'Neaktivni' },
] as const

const dateFormatter = new Intl.DateTimeFormat('sr-Latn-BA', {
  day: '2-digit',
  month: 'short',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
})

function emptyForm(): UserCreatePayload {
  return {
    username: '',
    email: '',
    first_name: '',
    last_name: '',
    is_active: true,
    is_staff: false,
    group_ids: [],
    password: '',
  }
}

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    ;[users.value, groups.value] = await Promise.all([listUsers(), listGroups()])
  } catch (error) {
    loadError.value = errorMessage(error)
  } finally {
    loading.value = false
  }
}

function openCreateDialog() {
  form.value = emptyForm()
  saveError.value = ''
  createDialog.value?.showModal()
}

function closeCreateDialog() {
  if (!saving.value) createDialog.value?.close()
}

async function submit() {
  if (!form.value.username || !form.value.email || !form.value.password || saving.value) return
  saving.value = true
  saveError.value = ''
  try {
    const user = await createUser(form.value)
    createDialog.value?.close()
    await router.push({ name: 'admin-user-detail', params: { userId: user.id } })
  } catch (error) {
    saveError.value = errorMessage(error)
  } finally {
    saving.value = false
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
        <h1 class="font-editorial text-headline-lg text-primary">Korisnici</h1>
        <p class="mt-2 max-w-reading text-body-md text-secondary">
          Upravljajte korisničkim nalozima, administratorskim pristupom i grupama.
        </p>
      </div>
      <button
        type="button"
        class="inline-flex min-h-11 shrink-0 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover"
        @click="openCreateDialog"
      >
        <AppIcon name="plus" class="size-[18px]" />
        Novi korisnik
      </button>
    </header>

    <section aria-label="Pregled korisnika" class="mt-7">
      <div class="grid gap-4 sm:grid-cols-3">
        <div class="rounded-card border border-border-subtle bg-surface p-5 shadow-paper">
          <p class="text-label-md text-secondary">Ukupno korisnika</p>
          <p class="mt-2 font-editorial text-headline-lg text-primary">{{ users.length }}</p>
        </div>
        <div class="rounded-card border border-border-subtle bg-surface p-5 shadow-paper">
          <p class="text-label-md text-secondary">Aktivni korisnici</p>
          <p class="mt-2 font-editorial text-headline-lg text-primary">
            {{ users.filter((user) => user.is_active).length }}
          </p>
        </div>
        <div class="rounded-card border border-border-subtle bg-surface p-5 shadow-paper">
          <p class="text-label-md text-secondary">Neaktivni korisnici</p>
          <p class="mt-2 font-editorial text-headline-lg text-primary">
            {{ users.filter((user) => !user.is_active).length }}
          </p>
          <p class="mt-1 text-code-sm text-secondary">‎</p>
        </div>
      </div>

      <div class="mt-6 flex flex-col gap-3 sm:flex-row">
        <label class="relative flex-1">
          <span class="sr-only">Pretraži korisnike</span>
          <AppIcon
            name="search"
            class="pointer-events-none absolute top-1/2 left-3 size-[18px] -translate-y-1/2 text-secondary"
          />
          <input
            v-model="search"
            type="search"
            placeholder="Pretraži po imenu, emailu ili grupi"
            class="min-h-11 w-full rounded-control border border-border-subtle bg-surface pr-4 pl-10 text-body-md text-primary focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none"
          />
        </label>
        <fieldset
          class="flex min-h-11 shrink-0 items-center rounded-full bg-surface-subtle p-1 text-code-sm"
        >
          <legend class="sr-only">Filtriraj prema aktivnosti</legend>
          <label
            v-for="option in statusOptions"
            :key="option.value"
            class="relative cursor-pointer rounded-full px-3 py-2 text-secondary hover:text-primary has-[:checked]:bg-surface has-[:checked]:text-primary has-[:checked]:shadow-sm has-[:focus-visible]:outline-2"
          >
            <input
              v-model="status"
              type="radio"
              name="user-status"
              :value="option.value"
              class="sr-only"
            />
            {{ option.label }}
          </label>
        </fieldset>
      </div>

      <div v-if="loading" role="status" class="py-16 text-center text-body-md text-secondary">
        <span
          class="mx-auto mb-3 block size-6 animate-spin rounded-full border-2 border-border-prominent border-t-primary"
        />
        Učitavanje korisnika…
      </div>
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
        v-else-if="filteredUsers.length"
        class="mt-6 overflow-hidden rounded-card border border-border-subtle bg-surface shadow-paper"
      >
        <div class="overflow-x-auto">
          <table class="w-full min-w-[820px] border-collapse text-left">
            <thead
              class="border-b border-border-subtle bg-surface-subtle text-code-sm text-secondary"
            >
              <tr>
                <th class="px-5 py-3 font-normal">Korisnik</th>
                <th class="px-5 py-3 font-normal">Grupe</th>
                <th class="px-5 py-3 font-normal">Posljednja prijava</th>
                <th class="px-5 py-3 text-center font-normal"></th>
                <th class="px-5 py-3 font-normal"><span class="sr-only">Akcije</span></th>
              </tr>
            </thead>
            <tbody class="divide-y divide-border-subtle">
              <tr v-for="user in filteredUsers" :key="user.id" class="hover:bg-interactive-hover">
                <td class="px-5 py-4">
                  <RouterLink
                    :to="{ name: 'admin-user-detail', params: { userId: user.id } }"
                    class="flex items-center gap-3"
                  >
                    <span
                      class="flex size-9 shrink-0 items-center justify-center rounded-full border border-border-subtle bg-surface-subtle text-secondary"
                    >
                      <AppIcon name="user" class="size-[18px]" />
                    </span>
                    <span class="min-w-0">
                      <span class="block text-label-md text-primary">
                        {{
                          [user.first_name, user.last_name].filter(Boolean).join(' ') ||
                          user.username
                        }}
                      </span>
                      <span class="mt-0.5 block text-code-sm text-secondary">
                        {{ user.email || 'email nije unesen' }}
                      </span>
                    </span>
                  </RouterLink>
                </td>
                <td class="px-5 py-4 text-code-sm text-secondary">
                  {{
                    user.groups.length
                      ? user.groups.map((group) => group.name).join(', ')
                      : user.is_staff
                        ? 'Administrator'
                        : 'Bez grupa'
                  }}
                </td>
                <td class="px-5 py-4 text-code-sm text-secondary">
                  {{
                    user.last_login
                      ? dateFormatter.format(new Date(user.last_login))
                      : 'Nije zabilježena'
                  }}
                </td>
                <td class="px-5 py-4 text-center align-middle">
                  <span
                    :class="user.is_active ? 'bg-emerald-600' : 'bg-secondary-fixed-dim'"
                    class="mx-auto block size-2 rounded-full"
                    :aria-label="user.is_active ? 'Aktivan korisnik' : 'Neaktivan korisnik'"
                    :title="user.is_active ? 'Aktivan korisnik' : 'Neaktivan korisnik'"
                  />
                </td>
                <td class="px-5 py-4 text-right">
                  <RouterLink
                    :to="{ name: 'admin-user-detail', params: { userId: user.id } }"
                    aria-label="Otvori korisnika"
                    class="inline-flex size-9 items-center justify-center rounded-control text-secondary hover:bg-surface-subtle hover:text-primary"
                  >
                    <AppIcon name="arrow" class="size-[18px]" />
                  </RouterLink>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <footer
          class="border-t border-border-subtle bg-surface-subtle px-5 py-3 text-code-sm text-secondary"
        >
          Prikazano {{ filteredUsers.length }} od {{ users.length }} korisnika
        </footer>
      </div>
      <div
        v-else
        class="mt-6 rounded-card border border-dashed border-border-prominent p-12 text-center"
      >
        <AppIcon :name="users.length ? 'search' : 'user'" class="mx-auto size-8 text-secondary" />
        <h2 class="mt-4 text-headline-sm text-primary">
          {{ users.length ? 'Nema rezultata' : 'Nema korisnika' }}
        </h2>
        <p class="mt-2 text-body-md text-secondary">
          {{
            users.length ? 'Promijenite pretragu ili filtere.' : 'Kreirajte prvi korisnički nalog.'
          }}
        </p>
      </div>
    </section>

    <dialog
      ref="createDialog"
      aria-labelledby="create-user-title"
      class="m-auto max-h-[90dvh] w-[calc(100%-2rem)] max-w-2xl overflow-y-auto rounded-card border border-border-prominent bg-surface p-0 text-on-surface shadow-paper backdrop:bg-primary/35"
      @click.self="closeCreateDialog"
    >
      <form class="p-6 sm:p-8" @submit.prevent="submit">
        <div class="flex items-start justify-between gap-4">
          <div>
            <h2 id="create-user-title" class="font-editorial text-headline-lg text-primary">
              Novi korisnik
            </h2>
            <p class="mt-2 text-body-md text-secondary">
              Unesite podatke naloga i odredite pristup dokumentima.
            </p>
          </div>
          <button
            type="button"
            aria-label="Zatvori"
            class="flex size-10 shrink-0 items-center justify-center rounded-control text-secondary hover:bg-interactive-hover"
            @click="closeCreateDialog"
          >
            <AppIcon name="close" class="size-5" />
          </button>
        </div>
        <UserForm v-model="form" :groups="groups" :disabled="saving" class="mt-7" />
        <div class="pt-6">
          <AppInput
            id="create-user-password"
            v-model="form.password"
            label="Početna lozinka"
            type="password"
            required
            autocomplete="new-password"
            :disabled="saving"
            compact-label
          />
          <p class="mt-2 text-code-sm text-secondary">
            Lozinka mora zadovoljiti sigurnosna pravila sistema.
          </p>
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
            :disabled="saving || !form.username || !form.email || !form.password"
            class="inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-wait disabled:opacity-60"
          >
            <span
              v-if="saving"
              class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
            />
            {{ saving ? 'Kreiranje…' : 'Kreiraj korisnika' }}
          </button>
        </div>
      </form>
    </dialog>
  </div>
</template>
