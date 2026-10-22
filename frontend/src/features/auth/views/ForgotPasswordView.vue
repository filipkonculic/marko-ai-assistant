<script setup lang="ts">
import AppButton from '../../../components/ui/AppButton.vue'
import AppIcon from '../../../components/ui/AppIcon.vue'
import AppInput from '../../../components/ui/AppInput.vue'
import AuthCard from '../components/AuthCard.vue'
import { useForgotPasswordForm } from '../composables/useForgotPasswordForm'

const { email, emailError, formError, busy, submitted, submit } = useForgotPasswordForm()
</script>

<template>
  <AuthCard labelled-by="forgot-password-title">
    <div class="mb-8 text-center">
      <div
        class="mb-4 inline-flex size-12 items-center justify-center rounded-card border border-border-subtle bg-surface-subtle text-primary"
      >
        <AppIcon name="key" class="size-6" />
      </div>
      <h1
        id="forgot-password-title"
        class="mb-2 font-editorial text-headline-mobile text-primary sm:text-headline-lg"
      >
        Zaboravljena lozinka
      </h1>
      <p v-if="!submitted" class="text-body-md text-secondary">
        Unesite email adresu povezanu s vašim nalogom.
      </p>
      <p v-else class="text-body-md text-secondary">Zahtjev za promjenu lozinke je obrađen.</p>
    </div>

    <div v-if="submitted" role="status" class="text-center">
      <p class="rounded-control bg-surface-subtle p-4 text-body-md text-secondary">
        Ako postoji nalog povezan sa unesenom email adresom, uputstvo za promjenu lozinke poslano je
        na tu adresu.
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
        id="reset-email"
        ref="emailInput"
        v-model="email"
        label="Email"
        name="email"
        type="email"
        autocomplete="email"
        autocapitalize="none"
        :spellcheck="false"
        maxlength="254"
        required
        :disabled="busy"
        :error="emailError"
        @update:model-value="emailError = ''"
      />
      <div class="pt-2">
        <AppButton type="submit" :loading="busy">
          {{ busy ? 'Slanje…' : 'Pošalji zahtjev' }}
          <AppIcon v-if="!busy" name="arrow" class="size-4" />
        </AppButton>
      </div>
    </form>
    <div class="mt-8 border-t border-border-subtle pt-4 text-center">
      <RouterLink :to="{ name: 'login' }" class="text-body-md text-secondary hover:text-primary">
        Povratak na prijavu
      </RouterLink>
    </div>
  </AuthCard>
</template>
