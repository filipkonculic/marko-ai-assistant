<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AppInput from '../../../../../components/ui/AppInput.vue'
import { errorMessage } from '../../../../../services/http'
import AdminLoadingState from '../../../components/AdminLoadingState.vue'
import { useAuthStore } from '../../../../auth/stores/auth'
import { listGroups } from '../../groups/services/groups'
import type { Group } from '../../groups/types'
import UserForm from '../components/UserForm.vue'
import { getUser, updateUser, updateUserPassword } from '../services/users'
import type { AdminUser, UserPayload } from '../types'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const userId = computed(() => Number(route.params.userId))
const user = ref<AdminUser | null>(null)
const groups = ref<Group[]>([])
const form = ref<UserPayload>(emptyForm())
const password = ref('')
const passwordConfirmation = ref('')
const loading = ref(true)
const saving = ref(false)
const changingPassword = ref(false)
const loadError = ref('')
const formError = ref('')
const formSuccess = ref('')
const passwordError = ref('')
const passwordSuccess = ref('')
const isOwnAccount = computed(() => auth.user?.id === userId.value)

function emptyForm(): UserPayload {
  return {
    username: '',
    email: '',
    first_name: '',
    last_name: '',
    is_active: true,
    is_staff: false,
    group_ids: [],
  }
}

function setUserForm(value: AdminUser) {
  form.value = {
    username: value.username,
    email: value.email,
    first_name: value.first_name,
    last_name: value.last_name,
    is_active: value.is_active,
    is_staff: value.is_staff,
    group_ids: value.is_staff ? [] : value.groups.map((group) => group.id),
  }
}

async function load() {
  if (!Number.isInteger(userId.value) || userId.value < 1) {
    await router.replace({ name: 'admin-users' })
    return
  }
  loading.value = true
  loadError.value = ''
  try {
    const [userValue, groupValues] = await Promise.all([getUser(userId.value), listGroups()])
    user.value = userValue
    groups.value = groupValues
    setUserForm(userValue)
  } catch (error) {
    loadError.value = errorMessage(error)
  } finally {
    loading.value = false
  }
}

async function save() {
  if (
    !form.value.username ||
    !form.value.email ||
    !form.value.first_name ||
    !form.value.last_name ||
    saving.value
  )
    return
  saving.value = true
  formError.value = ''
  formSuccess.value = ''
  try {
    user.value = await updateUser(userId.value, form.value)
    setUserForm(user.value)
    if (isOwnAccount.value) await auth.refreshSession()
    formSuccess.value = 'Izmjene su sačuvane.'
  } catch (error) {
    formError.value = errorMessage(error)
  } finally {
    saving.value = false
  }
}

async function changePassword() {
  passwordError.value = ''
  passwordSuccess.value = ''
  if (password.value !== passwordConfirmation.value) {
    passwordError.value = 'Lozinke se ne podudaraju.'
    return
  }
  if (!password.value || changingPassword.value) return
  changingPassword.value = true
  try {
    await updateUserPassword(userId.value, password.value)
    password.value = ''
    passwordConfirmation.value = ''
    passwordSuccess.value = 'Lozinka je promijenjena.'
  } catch (error) {
    passwordError.value = errorMessage(error)
  } finally {
    changingPassword.value = false
  }
}

onMounted(load)
</script>

<template>
  <div>
    <RouterLink
      :to="{ name: 'admin-users' }"
      class="inline-flex min-h-10 items-center gap-2 text-label-md text-secondary hover:text-primary"
    >
      <AppIcon name="arrow-left" class="size-[18px]" />
      Svi korisnici
    </RouterLink>

    <AdminLoadingState v-if="loading" label="Učitavanje korisnika…" />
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
    <template v-else-if="user">
      <header class="mt-4 border-b border-border-subtle pb-7">
        <div class="flex flex-wrap items-center gap-3">
          <p class="text-code-sm tracking-wide text-secondary uppercase">Korisnik #{{ user.id }}</p>
          <span
            :class="user.is_active ? 'bg-emerald-600' : 'bg-secondary-fixed-dim'"
            class="size-2 rounded-full"
            :aria-label="user.is_active ? 'Aktivan korisnik' : 'Neaktivan korisnik'"
            :title="user.is_active ? 'Aktivan korisnik' : 'Neaktivan korisnik'"
          />
        </div>
        <h1 class="mt-2 font-editorial text-headline-lg text-primary">
          {{ [user.first_name, user.last_name].filter(Boolean).join(' ') || user.username }}
        </h1>
        <p class="mt-2 max-w-reading text-body-md text-secondary">
          Uredite podatke naloga i članstvo u grupama.
        </p>
      </header>

      <div class="mt-7 grid items-start gap-6 xl:grid-cols-[minmax(0,5fr)_minmax(22rem,3fr)]">
        <section
          aria-labelledby="user-settings-title"
          class="rounded-card border border-border-subtle bg-surface p-6 shadow-paper sm:p-7"
        >
          <h2 id="user-settings-title" class="text-headline-sm text-primary">Podaci i pristup</h2>
          <p class="mt-1 text-body-md text-secondary">
            Ažurirajte osnovne podatke korisničkog naloga.
          </p>
          <form class="mt-6" @submit.prevent="save">
            <UserForm
              v-model="form"
              :groups="groups"
              :disabled="saving"
              :lock-access-options="isOwnAccount"
              id-prefix="edit-user"
            />
            <p v-if="formError" role="alert" class="mt-5 text-body-md text-error">
              {{ formError }}
            </p>
            <p v-if="formSuccess" role="status" class="mt-5 text-body-md text-emerald-800">
              {{ formSuccess }}
            </p>
            <div class="mt-7 flex justify-end">
              <button
                type="submit"
                :disabled="
                  saving ||
                  !form.username ||
                  !form.email ||
                  !form.first_name ||
                  !form.last_name
                "
                class="inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-wait disabled:opacity-60"
              >
                <span
                  v-if="saving"
                  class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
                />
                {{ saving ? 'Čuvanje…' : 'Sačuvaj izmjene' }}
              </button>
            </div>
          </form>
        </section>

        <section
          aria-labelledby="password-title"
          class="rounded-card border border-border-subtle bg-surface p-6 shadow-paper sm:p-7"
        >
          <h2 id="password-title" class="text-headline-sm text-primary">Promjena lozinke</h2>
          <p class="mt-1 text-body-md text-secondary">
            Postavite novu lozinku za ovaj korisnički nalog.
          </p>
          <form class="mt-6 space-y-5" @submit.prevent="changePassword">
            <AppInput
              id="new-password"
              v-model="password"
              label="Nova lozinka"
              type="password"
              required
              autocomplete="new-password"
              :disabled="changingPassword"
            />
            <AppInput
              id="confirm-password"
              v-model="passwordConfirmation"
              label="Ponovite lozinku"
              type="password"
              required
              autocomplete="new-password"
              :disabled="changingPassword"
            />
            <p v-if="passwordError" role="alert" class="text-body-md text-error">
              {{ passwordError }}
            </p>
            <p v-if="passwordSuccess" role="status" class="text-body-md text-emerald-800">
              {{ passwordSuccess }}
            </p>
            <button
              type="submit"
              :disabled="changingPassword || !password || !passwordConfirmation"
              class="inline-flex min-h-11 w-full items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-wait disabled:opacity-60"
            >
              <span
                v-if="changingPassword"
                class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
              />
              {{ changingPassword ? 'Čuvanje…' : 'Promijeni lozinku' }}
            </button>
          </form>
        </section>
      </div>
    </template>
  </div>
</template>
