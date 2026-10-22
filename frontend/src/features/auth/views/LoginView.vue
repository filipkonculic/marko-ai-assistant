<script setup lang="ts">
import AppIcon from '../../../components/ui/AppIcon.vue'
import AuthCard from '../components/AuthCard.vue'
import LoginForm from '../components/LoginForm.vue'
</script>

<template>
  <AuthCard labelled-by="login-title">
    <div class="mb-8 text-center">
      <div
        class="mb-4 inline-flex size-12 items-center justify-center rounded-card border border-border-subtle bg-surface-subtle text-primary"
      >
        <AppIcon name="login" class="size-6" />
      </div>
      <h1
        id="login-title"
        class="mb-1 font-editorial text-headline-mobile text-primary sm:text-headline-lg"
      >
        Dobrodošli
      </h1>
      <p class="text-body-md text-secondary">
        Pronađite informacije i obavljajte zadatke uz Marka.
      </p>
    </div>
    <p
      v-if="$route.query.expired === '1'"
      role="status"
      class="mb-4 rounded-control bg-surface-subtle p-3 text-body-md text-secondary"
    >
      Vaša sesija je istekla. Prijavite se ponovo.
    </p>
    <LoginForm />
    <div class="mt-8 border-t border-border-subtle pt-4 text-center">
      <p class="flex flex-wrap items-center justify-center gap-1.5 text-body-md text-secondary">
        <AppIcon name="key" class="size-4" />
        <RouterLink :to="{ name: 'forgot-password' }" class="hover:text-primary">
          <span>Zaboravili ste lozinku?</span>
        </RouterLink>
      </p>
    </div>
  </AuthCard>
</template>
