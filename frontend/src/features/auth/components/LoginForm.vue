<script setup lang="ts">
import AppButton from '../../../components/ui/AppButton.vue'
import AppIcon from '../../../components/ui/AppIcon.vue'
import AppInput from '../../../components/ui/AppInput.vue'
import { useLoginForm } from '../composables/useLoginForm'

const {
  auth,
  username,
  password,
  showPassword,
  usernameError,
  passwordError,
  formError,
  clearError,
  submit,
} = useLoginForm()
</script>

<template>
  <form class="space-y-4" novalidate :aria-busy="auth.busy" @submit.prevent="submit">
    <div
      v-if="formError"
      ref="errorBox"
      role="alert"
      tabindex="-1"
      class="rounded-control bg-error-container p-3 text-body-md text-on-error-container focus-visible:outline-none"
    >
      {{ formError }}
    </div>
    <AppInput
      id="username"
      ref="usernameInput"
      v-model="username"
      label="Korisničko ime"
      name="username"
      autocomplete="username"
      autocapitalize="none"
      :spellcheck="false"
      placeholder="Vaše korisničko ime"
      :maxlength="150"
      required
      :disabled="auth.busy"
      :error="usernameError"
      @update:model-value="clearError('username')"
    >
      <template #leading><AppIcon name="user" class="size-[18px]" /></template>
    </AppInput>
    <AppInput
      id="password"
      ref="passwordInput"
      v-model="password"
      label="Lozinka"
      name="password"
      autocomplete="current-password"
      :type="showPassword ? 'text' : 'password'"
      placeholder="••••••••••••"
      required
      :disabled="auth.busy"
      :error="passwordError"
      @update:model-value="clearError('password')"
    >
      <template #leading><AppIcon name="lock" class="size-[18px]" /></template>
      <template #trailing>
        <button
          type="button"
          class="flex size-10 items-center justify-center rounded-control text-secondary hover:text-primary"
          :aria-label="showPassword ? 'Sakrij lozinku' : 'Prikaži lozinku'"
          :aria-pressed="showPassword"
          :disabled="auth.busy"
          @click="showPassword = !showPassword"
        >
          <AppIcon :name="showPassword ? 'eye-off' : 'eye'" class="size-[18px]" />
        </button>
      </template>
    </AppInput>
    <div class="pt-2">
      <AppButton type="submit" :loading="auth.busy">
        {{ auth.busy ? 'Prijavljivanje…' : 'Prijavi se' }}
        <AppIcon v-if="!auth.busy" name="arrow" class="size-4" />
      </AppButton>
    </div>
  </form>
</template>
