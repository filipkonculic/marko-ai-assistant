<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppButton from './components/ui/AppButton.vue'
import AppLogo from './components/ui/AppLogo.vue'
import { useAuthStore } from './features/auth/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()
const showApplication = computed(() => route.meta.application === true && auth.isAuthenticated)
const retrying = ref(false)

async function retry() {
  if (retrying.value) return
  retrying.value = true
  try {
    await auth.refreshSession()
    if (auth.status !== 'unavailable') {
      await router.replace({ name: auth.isAuthenticated ? 'chat' : 'login' })
    }
  } finally {
    retrying.value = false
  }
}

async function checkOnReturn() {
  if (document.visibilityState !== 'visible' || !auth.isAuthenticated || auth.busy) return
  await auth.refreshSession()
  if (auth.status === 'anonymous') {
    await router.replace({ name: 'login', query: { expired: '1' } })
  }
}

onMounted(() => document.addEventListener('visibilitychange', checkOnReturn))
onUnmounted(() => document.removeEventListener('visibilitychange', checkOnReturn))
</script>

<template>
  <RouterView v-if="showApplication" />
  <div v-else class="flex min-h-dvh flex-col">
    <header class="mx-auto flex w-full max-w-app items-center gap-3 px-6 py-5">
      <AppLogo class="size-7 shrink-0" />
      <span class="text-headline-sm text-primary"
        >Marko <span class="ml-1 text-xs font-normal text-secondary">AI asistent</span></span
      >
    </header>
    <main id="main" class="flex w-full flex-1 items-start justify-center px-4 py-8">
      <div
        v-if="auth.status === 'unknown'"
        role="status"
        class="text-center text-body-md text-secondary"
      >
        <span
          class="mx-auto mb-4 block size-6 animate-spin rounded-full border-2 border-border-prominent border-t-primary"
          aria-hidden="true"
        />
        Provjera prijave…
      </div>
      <section
        v-else-if="auth.status === 'unavailable'"
        aria-labelledby="connection-title"
        class="w-full max-w-login rounded-card border border-border-subtle bg-surface p-8 text-center shadow-paper"
      >
        <h1 id="connection-title" class="font-editorial text-headline-lg">Veza nije dostupna</h1>
        <p role="alert" class="mt-4 text-body-md text-secondary">{{ auth.connectionError }}</p>
        <AppButton class="mt-6" :loading="retrying" @click="retry">Pokušaj ponovo</AppButton>
      </section>
      <RouterView v-else />
    </main>
    <footer
      class="mx-auto flex w-full max-w-app flex-wrap justify-between gap-2 border-t border-border-subtle px-6 py-5 text-secondary"
    >
      <span class="text-xs font-normal">Filip Konculić, 2026.</span>
    </footer>
  </div>
</template>
