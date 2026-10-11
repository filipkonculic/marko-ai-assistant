<script setup lang="ts">
import { nextTick, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppButton from '../../../components/ui/AppButton.vue'
import AppIcon from '../../../components/ui/AppIcon.vue'
import AppInput from '../../../components/ui/AppInput.vue'
import { ApiError, errorMessage } from '../../../services/http'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()
const username = ref('')
const password = ref('')
const showPassword = ref(false)
const usernameError = ref('')
const passwordError = ref('')
const formError = ref('')
const usernameInput = ref<InstanceType<typeof AppInput> | null>(null)
const passwordInput = ref<InstanceType<typeof AppInput> | null>(null)
const errorBox = ref<HTMLDivElement | null>(null)

function clearError(field: 'username' | 'password') {
  if (field === 'username') usernameError.value = ''
  else passwordError.value = ''
  formError.value = ''
}

async function submit() {
  if (auth.busy) return
  formError.value = ''
  usernameError.value = username.value.trim() ? '' : 'Unesite korisničko ime.'
  passwordError.value = password.value ? '' : 'Unesite lozinku.'
  if (usernameError.value || passwordError.value) {
    await nextTick()
    if (usernameError.value) usernameInput.value?.focus()
    else passwordInput.value?.focus()
    return
  }
  try {
    await auth.login({ username: username.value.trim(), password: password.value })
    password.value = ''
    showPassword.value = false
    await router.replace({ name: 'chat' })
  } catch (error) {
    if (error instanceof ApiError && error.status === 400) {
      formError.value = 'Korisničko ime ili lozinka nisu ispravni.'
    } else {
      formError.value = errorMessage(error)
    }
    await nextTick()
    errorBox.value?.focus()
  }
}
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
