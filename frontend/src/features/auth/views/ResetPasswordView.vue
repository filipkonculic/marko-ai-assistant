<script setup lang="ts">
import AppButton from '../../../components/ui/AppButton.vue'
import AppIcon from '../../../components/ui/AppIcon.vue'
import AppInput from '../../../components/ui/AppInput.vue'
import AuthCard from '../components/AuthCard.vue'
import { useResetPasswordForm } from '../composables/useResetPasswordForm'

const {
  password,
  passwordConfirmation,
  passwordError,
  confirmationError,
  formError,
  busy,
  completed,
  submit,
} = useResetPasswordForm()
</script>

<template>
  <AuthCard labelled-by="reset-password-title">
    <div class="mb-8 text-center">
      <div
        class="mb-4 inline-flex size-12 items-center justify-center rounded-card border border-border-subtle bg-surface-subtle text-primary"
      >
        <AppIcon name="lock" class="size-6" />
      </div>
      <h1
        id="reset-password-title"
        class="mb-1 font-editorial text-headline-mobile text-primary sm:text-headline-lg"
      >
        Nova lozinka
      </h1>
      <p v-if="!completed" class="text-body-md text-secondary">
        Postavite novu lozinku za svoj nalog.
      </p>
      <p v-else class="text-body-md text-secondary">Lozinka je uspješno promijenjena.</p>
    </div>

    <div v-if="completed" role="status" class="text-center">
      <p class="rounded-control bg-surface-subtle p-4 text-body-md text-secondary">
        Sada se možete prijaviti novom lozinkom.
      </p>
    </div>

    <form v-else class="space-y-4" novalidate :aria-busy="busy" @submit.prevent="submit">
      <p
        v-if="formError"
        role="alert"
        class="rounded-control bg-error-container p-3 text-body-md text-on-error-container"
      >
        {{ formError }}
      </p>
      <AppInput
        id="new-password"
        ref="passwordInput"
        v-model="password"
        label="Nova lozinka"
        name="new-password"
        autocomplete="new-password"
        type="password"
        required
        :disabled="busy"
        :error="passwordError"
        @update:model-value="passwordError = ''"
      >
        <template #leading><AppIcon name="lock" class="size-[18px]" /></template>
      </AppInput>
      <AppInput
        id="password-confirmation"
        ref="confirmationInput"
        v-model="passwordConfirmation"
        label="Ponovite novu lozinku"
        name="password-confirmation"
        autocomplete="new-password"
        type="password"
        required
        :disabled="busy"
        :error="confirmationError"
        @update:model-value="confirmationError = ''"
      >
        <template #leading><AppIcon name="lock" class="size-[18px]" /></template>
      </AppInput>
      <div class="pt-2">
        <AppButton type="submit" :loading="busy">
          {{ busy ? 'Čuvanje…' : 'Sačuvaj novu lozinku' }}
        </AppButton>
      </div>
    </form>
  </AuthCard>
</template>
