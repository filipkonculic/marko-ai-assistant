<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppDropdown from '../../../components/ui/AppDropdown.vue'
import AppIcon from '../../../components/ui/AppIcon.vue'
import AppLogo from '../../../components/ui/AppLogo.vue'
import { errorMessage } from '../../../services/http'
import { useAuthStore } from '../../auth/stores/auth'
import { getUserDisplayName, getUserRoleLabel } from '../../auth/user'
import AdminNavigation from '../components/AdminNavigation.vue'

const auth = useAuthStore()
const userRole = computed(() => getUserRoleLabel(auth.user))
const userDisplayName = computed(() => getUserDisplayName(auth.user))
const router = useRouter()
const logoutError = ref('')

async function logout() {
  logoutError.value = ''
  try {
    await auth.logout()
    await router.replace({ name: 'login' })
  } catch (error) {
    logoutError.value = errorMessage(error)
  }
}
</script>

<template>
  <div class="min-h-dvh bg-background lg:flex">
    <aside
      class="sticky top-0 hidden h-dvh w-64 shrink-0 flex-col border-r border-border-subtle bg-surface-subtle p-4 lg:flex"
    >
      <RouterLink
        :to="{ name: 'chat', query: { new: '1' } }"
        class="flex min-h-11 items-center gap-3 px-2"
      >
        <AppLogo class="size-7" />
        <span class="text-headline-sm text-primary">Dane</span>
      </RouterLink>
      <AdminNavigation class="mt-8 flex-1" />
      <div class="border-t border-border-subtle pt-4">
        <AppDropdown>
          <template #trigger>
            <span class="flex w-full items-center gap-3 p-2">
              <span
                class="flex size-9 shrink-0 items-center justify-center rounded-full border border-border-subtle bg-surface"
              >
                <AppIcon name="user" class="size-[18px] text-secondary" />
              </span>
              <span class="min-w-0 text-left">
                <span class="block truncate text-label-md text-primary" :title="userDisplayName">
                  {{ userDisplayName }}
                </span>
                <span class="mt-0.5 block truncate text-code-sm text-secondary" :title="userRole">
                  {{ userRole }}
                </span>
              </span>
              <AppIcon
                name="chevron-down"
                class="ml-auto size-4 shrink-0 rotate-180 transition-transform group-open:rotate-0"
              />
            </span>
          </template>
          <template #default>
            <RouterLink
              :to="{ name: 'chat', query: { new: '1' } }"
              class="flex min-h-11 items-center gap-3 rounded-control px-3 text-label-md text-secondary hover:bg-interactive-hover hover:text-primary"
            >
              <AppIcon name="arrow-left" class="size-[18px]" />
              Nazad na razgovore
            </RouterLink>
            <button
              type="button"
              :disabled="auth.busy"
              class="flex min-h-11 w-full items-center gap-3 rounded-control px-3 text-label-md text-secondary hover:bg-interactive-hover hover:text-primary disabled:opacity-60"
              @click="logout"
            >
              <AppIcon name="logout" class="size-[18px]" />
              {{ auth.busy ? 'Odjavljivanje…' : 'Odjavi se' }}
            </button>
          </template>
        </AppDropdown>
        <p v-if="logoutError" role="alert" class="mt-2 text-body-md text-error">
          {{ logoutError }}
        </p>
      </div>
    </aside>

    <div class="min-w-0 flex-1">
      <header class="border-b border-border-subtle bg-surface-subtle px-4 py-3 lg:hidden">
        <div class="flex items-center justify-between gap-4">
          <RouterLink
            :to="{ name: 'chat', query: { new: '1' } }"
            class="flex items-center gap-2 text-headline-sm text-primary"
          >
            <AppLogo class="size-6" />
            Dane
          </RouterLink>
          <RouterLink
            :to="{ name: 'chat', query: { new: '1' } }"
            class="text-label-md text-secondary"
          >
            Razgovori
          </RouterLink>
        </div>
        <AdminNavigation compact class="mt-3" />
      </header>
      <main id="main" class="mx-auto w-full max-w-app px-4 py-8 sm:px-8 lg:py-10">
        <RouterView />
      </main>
    </div>
  </div>
</template>
