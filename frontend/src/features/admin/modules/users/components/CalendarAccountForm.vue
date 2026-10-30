<script setup lang="ts">
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AppInput from '../../../../../components/ui/AppInput.vue'
import { useCalendarAccount } from '../composables/useCalendarAccount'

const props = withDefaults(defineProps<{ userId: number; readOnly?: boolean }>(), {
  readOnly: false,
})
const {
  account,
  form,
  appPassword,
  calendarOptions,
  loading,
  saving,
  checking,
  error,
  success,
  save,
  check,
  selectCalendar,
} = useCalendarAccount(props.userId)
</script>

<template>
  <section
    aria-labelledby="calendar-account-title"
    class="rounded-card border border-border-subtle bg-surface p-6 shadow-paper sm:p-7"
  >
    <h2 id="calendar-account-title" class="text-headline-sm text-primary">Nextcloud kalendar</h2>
    <p class="mt-1 text-body-md text-secondary">
      Povežite korisnički Nextcloud nalog i odaberite kalendar za kreiranje događaja.
    </p>

    <div v-if="loading" class="mt-6 text-body-md text-secondary">Učitavanje postavki…</div>
    <form v-else class="mt-6 space-y-5" @submit.prevent="save">
      <AppInput
        id="nextcloud-username"
        v-model="form.username"
        label="Korisničko ime"
        required
        autocomplete="off"
        :disabled="readOnly || saving || checking"
      />
      <AppInput
        v-if="!readOnly"
        id="nextcloud-app-password"
        v-model="appPassword"
        label="Lozinka"
        type="password"
        autocomplete="new-password"
        :placeholder="account?.has_app_password ? 'Ostavite prazno da zadržite postojeću' : ''"
        :required="!account?.has_app_password"
        :disabled="readOnly || saving || checking"
      />
      <div>
        <div class="flex min-h-9 items-center justify-between gap-4">
          <label for="nextcloud-calendar" class="text-label-md text-primary">Kalendar</label>
          <button
            v-if="!readOnly"
            type="button"
            :disabled="checking || saving"
            aria-label="Osvježi kalendare"
            title="Osvježi kalendare"
            class="inline-flex size-9 shrink-0 items-center justify-center rounded-control text-secondary hover:bg-surface-subtle hover:text-primary disabled:opacity-60"
            @click="check"
          >
            <AppIcon name="refresh" class="size-[18px]" :class="{ 'animate-spin': checking }" />
          </button>
        </div>
        <p
          v-if="readOnly"
          class="mt-2 flex min-h-11 w-full items-center rounded-control border border-border-subtle bg-surface-container-lowest px-3 text-body-md text-primary opacity-60"
        >
          {{ form.calendar_display_name }}
        </p>
        <div v-else class="relative">
          <select
            id="nextcloud-calendar"
            :value="form.calendar_url"
            required
            class="mt-2 h-11 w-full appearance-none rounded-control border border-border-subtle bg-surface-container-lowest py-2.5 pr-10 pl-4 text-body-md text-primary transition-colors duration-75 focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
            :disabled="saving || checking"
            @change="selectCalendar(($event.target as HTMLSelectElement).value)"
          >
            <option v-for="calendar in calendarOptions" :key="calendar.url" :value="calendar.url">
              {{ calendar.display_name }}
            </option>
          </select>
          <AppIcon
            name="chevron-down"
            class="pointer-events-none absolute right-3 bottom-3 size-[18px] text-secondary"
          />
        </div>
        <p v-if="!readOnly" class="mt-2 text-code-sm text-secondary">
          Osvježite listu nakon unosa kredencijala da učitate dostupne kalendare.
        </p>
      </div>
      <p v-if="error" role="alert" class="text-body-md text-error">{{ error }}</p>
      <p v-if="success" role="status" class="text-body-md text-emerald-800">{{ success }}</p>

      <div v-if="!readOnly" class="flex flex-wrap justify-end gap-3">
        <button
          type="submit"
          :disabled="
            saving ||
            checking ||
            !form.username ||
            !form.calendar_url ||
            (!account?.has_app_password && !appPassword)
          "
          class="inline-flex min-h-11 items-center justify-center rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:opacity-60"
        >
          {{ saving ? 'Čuvanje…' : 'Sačuvaj izmjene' }}
        </button>
      </div>
    </form>
  </section>
</template>
