<script setup lang="ts">
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AppInput from '../../../../../components/ui/AppInput.vue'
import AdminLoadingState from '../../../components/AdminLoadingState.vue'
import CalendarAccountForm from '../components/CalendarAccountForm.vue'
import UserForm from '../components/UserForm.vue'
import { useUserDetail } from '../composables/useUserDetail'

const {
  user,
  groups,
  form,
  password,
  passwordConfirmation,
  loading,
  saving,
  changingPassword,
  loadError,
  formError,
  formSuccess,
  passwordError,
  passwordSuccess,
  isOwnAccount,
  calendarEnabled,
  load,
  save,
  changePassword,
} = useUserDetail()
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
          <span
            v-if="!user.is_active"
            role="img"
            aria-label="Arhivirano"
            title="Arhivirano"
            class="inline-flex text-secondary"
          >
            <AppIcon name="archive" class="size-4" />
          </span>
          <p class="text-code-sm tracking-wide text-secondary uppercase">Korisnik #{{ user.id }}</p>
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
              :disabled="saving || !user.is_active"
              :lock-access-options="isOwnAccount"
              id-prefix="edit-user"
            />
            <p v-if="formError" role="alert" class="mt-5 text-body-md text-error">
              {{ formError }}
            </p>
            <p v-if="formSuccess" role="status" class="mt-5 text-body-md text-emerald-800">
              {{ formSuccess }}
            </p>
            <div v-if="user.is_active" class="mt-7 flex justify-end">
              <button
                type="submit"
                :disabled="
                  saving || !form.username || !form.email || !form.first_name || !form.last_name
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
          v-if="user.is_active"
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

      <div v-if="calendarEnabled" class="mt-6">
        <CalendarAccountForm :user-id="user.id" :read-only="!user.is_active" />
      </div>
    </template>
  </div>
</template>
