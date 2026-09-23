<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppIcon from '../../../../components/ui/AppIcon.vue'
import AppInput from '../../../../components/ui/AppInput.vue'
import { errorMessage } from '../../../../services/http'
import { getGroup, updateGroup } from '../services/groups'
import type { Group, GroupPayload } from '../types'

const route = useRoute()
const router = useRouter()
const groupId = computed(() => Number(route.params.groupId))
const group = ref<Group | null>(null)
const form = ref<GroupPayload>({ name: '' })
const loading = ref(true)
const saving = ref(false)
const loadError = ref('')
const formError = ref('')
const formSuccess = ref('')

async function load() {
  if (!Number.isInteger(groupId.value) || groupId.value < 1) {
    await router.replace({ name: 'admin-groups' })
    return
  }
  loading.value = true
  loadError.value = ''
  try {
    group.value = await getGroup(groupId.value)
    form.value = { name: group.value.name }
  } catch (error) {
    loadError.value = errorMessage(error)
  } finally {
    loading.value = false
  }
}

async function save() {
  if (!form.value.name || saving.value) return
  saving.value = true
  formError.value = ''
  formSuccess.value = ''
  try {
    group.value = await updateGroup(groupId.value, form.value)
    form.value = { name: group.value.name }
    formSuccess.value = 'Izmjene su sačuvane.'
  } catch (error) {
    formError.value = errorMessage(error)
  } finally {
    saving.value = false
  }
}

onMounted(load)
</script>

<template>
  <div>
    <RouterLink
      :to="{ name: 'admin-groups' }"
      class="inline-flex min-h-10 items-center gap-2 text-label-md text-secondary hover:text-primary"
    >
      <AppIcon name="arrow-left" class="size-[18px]" />
      Sve grupe
    </RouterLink>

    <div v-if="loading" role="status" class="py-20 text-center text-body-md text-secondary">
      <span
        class="mx-auto mb-3 block size-6 animate-spin rounded-full border-2 border-border-prominent border-t-primary"
      />
      Učitavanje grupe…
    </div>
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
    <template v-else-if="group">
      <header class="mt-4 border-b border-border-subtle pb-7">
        <p class="text-code-sm tracking-wide text-secondary uppercase">Grupa #{{ group.id }}</p>
        <h1 class="mt-2 font-editorial text-headline-lg text-primary">{{ group.name }}</h1>
        <p class="mt-2 max-w-reading text-body-md text-secondary">
          Uredite naziv korisničke grupe.
        </p>
      </header>

      <section
        aria-labelledby="group-settings-title"
        class="mt-7 rounded-card border border-border-subtle bg-surface p-6 shadow-paper sm:p-7"
      >
        <h2 id="group-settings-title" class="text-headline-sm text-primary">Podaci grupe</h2>
        <p class="mt-1 text-body-md text-secondary">Ažurirajte naziv grupe.</p>
        <form class="mt-6" @submit.prevent="save">
          <AppInput
            id="edit-group-name"
            v-model.trim="form.name"
            label="Naziv grupe"
            required
            maxlength="150"
            :disabled="saving"
          />
          <p v-if="formError" role="alert" class="mt-5 text-body-md text-error">{{ formError }}</p>
          <p v-if="formSuccess" role="status" class="mt-5 text-body-md text-emerald-800">
            {{ formSuccess }}
          </p>
          <div class="mt-7 flex justify-end">
            <button
              type="submit"
              :disabled="saving || !form.name"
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
    </template>
  </div>
</template>
