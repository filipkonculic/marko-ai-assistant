<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AppInput from '../../../../../components/ui/AppInput.vue'
import { errorMessage } from '../../../../../services/http'
import AdminLoadingState from '../../../components/AdminLoadingState.vue'
import RevisionActivationDialog from '../components/RevisionActivationDialog.vue'
import RevisionEditorDialog from '../components/RevisionEditorDialog.vue'
import {
  activateRevision,
  checkLlmEndpoint,
  createDraft,
  getFunctionality,
  getProfile,
  getRevisionImpact,
  listEmbeddingModels,
  listLlmEndpoints,
  listRerankerModels,
  listRevisions,
  updateProfile,
  updateRevision,
} from '../services/runtimeConfig'
import type {
  ConfigurationProfile,
  ConfigurationRevision,
  Functionality,
  LlmEndpoint,
  ModelCatalogEntry,
  RevisionImpact,
  RevisionPayload,
} from '../types'

const route = useRoute()
const functionalityCode = computed(() => String(route.params.functionalityCode ?? ''))
const profileId = computed(() => Number(route.params.profileId))
const functionality = ref<Functionality | null>(null)
const profile = ref<ConfigurationProfile | null>(null)
const profileForm = ref({ name: '', description: '' })
const revisions = ref<ConfigurationRevision[]>([])
const endpoints = ref<LlmEndpoint[]>([])
const embeddingModels = ref<ModelCatalogEntry[]>([])
const rerankerModels = ref<ModelCatalogEntry[]>([])
const llmModels = ref<string[]>([])
const loading = ref(true)
const loadError = ref('')
const profileSaving = ref(false)
const profileError = ref('')
const profileSuccess = ref('')
const actionMessage = ref('')
const actionError = ref('')
const draftError = ref('')
const activationError = ref('')
const saving = ref(false)
const activating = ref(false)
const impact = ref<RevisionImpact | null>(null)
const selectedRevision = ref<ConfigurationRevision | null>(null)
const draftDialog = ref<InstanceType<typeof RevisionEditorDialog> | null>(null)
const activationDialog = ref<InstanceType<typeof RevisionActivationDialog> | null>(null)
const draftForm = ref<RevisionPayload | null>(null)
const formEditable = ref(false)

const isActiveProfile = computed(() => profile.value?.id === functionality.value?.active_profile_id)
const activeRevisionId = computed(() => functionality.value?.active_revision_id ?? null)
const existingDraft = computed(
  () => revisions.value.find((revision) => revision.status === 'draft') ?? null,
)
const dateFormatter = new Intl.DateTimeFormat('sr-Latn-BA', {
  day: '2-digit',
  month: 'short',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
})
function revisionPayload(revision?: ConfigurationRevision | null): RevisionPayload {
  return {
    system_rules: revision?.system_rules ?? '',
    fallback_answer: revision?.fallback_answer ?? '',
    llm_endpoint: revision?.llm_endpoint ?? null,
    llm_model_name: revision?.llm_model_name ?? '',
    llm_temperature: revision?.llm_temperature ?? null,
    llm_max_tokens: revision?.llm_max_tokens ?? null,
    llm_timeout_seconds: revision?.llm_timeout_seconds ?? null,
    retrieval_top_k: revision?.retrieval_top_k ?? null,
    min_relevance_score: revision?.min_relevance_score ?? null,
    use_reranking: revision?.use_reranking ?? false,
    reranker_model: revision?.reranker_model ?? null,
    rerank_top_k: revision?.rerank_top_k ?? null,
    min_rerank_score: revision?.min_rerank_score ?? null,
    use_rerank_score_margin: revision?.use_rerank_score_margin ?? false,
    rerank_score_margin: revision?.rerank_score_margin ?? null,
    embedding_model: revision?.embedding_model ?? null,
    chunk_size: revision?.chunk_size ?? null,
    vector_store_implementation: revision?.vector_store_implementation ?? '',
  }
}

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    const [
      functionalityValue,
      profileValue,
      revisionValues,
      endpointValues,
      embeddingValues,
      rerankerValues,
    ] = await Promise.all([
      getFunctionality(functionalityCode.value),
      getProfile(profileId.value),
      listRevisions(profileId.value),
      listLlmEndpoints(),
      listEmbeddingModels(),
      listRerankerModels(),
    ])
    functionality.value = functionalityValue
    if (profileValue.functionality_code !== functionalityCode.value) {
      throw new Error('Konfiguracijski profil ne pripada odabranoj funkcionalnosti.')
    }
    profile.value = profileValue
    profileForm.value = {
      name: profile.value.name,
      description: profile.value.description,
    }
    revisions.value = revisionValues
    endpoints.value = endpointValues.filter((item) => item.is_active)
    embeddingModels.value = embeddingValues.filter((item) => item.is_active)
    rerankerModels.value = rerankerValues.filter((item) => item.is_active)
  } catch (error) {
    loadError.value = error instanceof Error ? error.message : errorMessage(error)
  } finally {
    loading.value = false
  }
}

async function refreshRevisions() {
  revisions.value = await listRevisions(profileId.value)
}

async function refreshActivationState() {
  const [functionalityValue, revisionValues] = await Promise.all([
    getFunctionality(functionalityCode.value),
    listRevisions(profileId.value),
  ])
  functionality.value = functionalityValue
  revisions.value = revisionValues
}

async function saveProfile() {
  if (!profileForm.value.name || profileSaving.value) return
  profileSaving.value = true
  profileError.value = ''
  profileSuccess.value = ''
  try {
    profile.value = await updateProfile(
      profileId.value,
      profileForm.value.name,
      profileForm.value.description,
    )
    profileForm.value = {
      name: profile.value.name,
      description: profile.value.description,
    }
    profileSuccess.value = 'Izmjene su sačuvane.'
  } catch (error) {
    profileError.value = errorMessage(error)
  } finally {
    profileSaving.value = false
  }
}

async function openPreview(revision: ConfigurationRevision) {
  draftError.value = ''
  selectedRevision.value = revision
  formEditable.value = false
  draftForm.value = revisionPayload(revision)
  draftDialog.value?.showModal()
  if (draftForm.value.llm_endpoint) await loadModels(draftForm.value.llm_endpoint)
}
async function openDraft(source?: ConfigurationRevision | null) {
  actionError.value = ''
  draftError.value = ''
  let base = source ?? existingDraft.value
  if (!base) {
    try {
      base = await createDraft(profileId.value)
      revisions.value = await listRevisions(profileId.value)
    } catch (error) {
      actionError.value = errorMessage(error)
      return
    }
  }
  selectedRevision.value = base
  formEditable.value = true
  draftForm.value = revisionPayload(base)
  draftDialog.value?.showModal()
  if (draftForm.value.llm_endpoint) await loadModels(draftForm.value.llm_endpoint)
}
async function saveDraft() {
  if (!selectedRevision.value || !draftForm.value || saving.value) return
  saving.value = true
  draftError.value = ''
  try {
    await updateRevision(selectedRevision.value.id, draftForm.value)
    draftDialog.value?.close()
    actionMessage.value = 'Nacrt je sačuvan.'
    await refreshRevisions()
  } catch (error) {
    draftError.value = errorMessage(error)
  } finally {
    saving.value = false
  }
}
async function openActivation(revision: ConfigurationRevision) {
  actionError.value = ''
  activationError.value = ''
  selectedRevision.value = revision
  try {
    impact.value = await getRevisionImpact(revision.id)
    activationDialog.value?.showModal()
  } catch (error) {
    actionError.value = errorMessage(error)
  }
}
function canActivate(revision: ConfigurationRevision) {
  return ['draft', 'archived'].includes(revision.status)
}
function openRevision(revision: ConfigurationRevision) {
  if (revision.status === 'draft') {
    void openDraft(revision)
  } else {
    void openPreview(revision)
  }
}
async function activateSelectedRevision() {
  if (!selectedRevision.value || activating.value) return
  activating.value = true
  activationError.value = ''
  try {
    await activateRevision(selectedRevision.value.id)
    activationDialog.value?.close()
    actionMessage.value = 'Revizija je aktivirana.'
    await refreshActivationState()
  } catch (error) {
    activationError.value = errorMessage(error)
  } finally {
    activating.value = false
  }
}
async function loadModels(endpointId: number) {
  llmModels.value = []
  if (!endpointId) return
  try {
    const result = await checkLlmEndpoint(endpointId)
    if (result.available) llmModels.value = result.models
  } catch {
    // Ručni unos modela ostaje dostupan.
  }
}
watch([functionalityCode, profileId], load)
onMounted(load)
</script>

<template>
  <div>
    <RouterLink
      :to="{ name: 'admin-functionality-configurations', params: { functionalityCode } }"
      class="inline-flex min-h-10 items-center gap-2 text-label-md text-secondary hover:text-primary"
    >
      <AppIcon name="arrow-left" class="size-[18px]" /> Svi profili
    </RouterLink>
    <AdminLoadingState v-if="loading" class="mt-5" label="Učitavanje profila…" />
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
    <template v-else-if="profile">
      <header
        class="mt-4 flex flex-col gap-5 border-b border-border-subtle pb-6 sm:flex-row sm:items-end sm:justify-between"
      >
        <div>
          <div class="flex items-center gap-3">
            <p class="text-code-sm tracking-wide text-secondary uppercase">
              Konfiguracijski profil #{{ profile.id }}
            </p>
            <span
              :class="isActiveProfile ? 'bg-emerald-600' : 'bg-secondary-fixed-dim'"
              class="size-2 rounded-full"
              :aria-label="isActiveProfile ? 'Aktivan profil' : 'Neaktivan profil'"
              :title="isActiveProfile ? 'Aktivan profil' : 'Neaktivan profil'"
            />
          </div>
          <h1 class="mt-2 font-editorial text-headline-lg text-primary">{{ profile.name }}</h1>
          <p class="mt-2 max-w-reading text-body-md text-secondary">
            {{ profile.description || 'Profil nema opis.' }}
          </p>
        </div>
        <button
          type="button"
          :disabled="saving || activating"
          class="inline-flex min-h-11 shrink-0 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover"
          @click="openDraft()"
        >
          <AppIcon :name="existingDraft ? 'edit' : 'plus'" class="size-[18px]" />
          {{ existingDraft ? 'Nastavi nacrt' : 'Novi nacrt' }}
        </button>
      </header>

      <p
        v-if="actionMessage"
        role="status"
        class="mt-6 rounded-card bg-emerald-50 p-4 text-body-md text-emerald-800"
      >
        {{ actionMessage }}
      </p>
      <p
        v-if="actionError"
        role="alert"
        class="mt-6 rounded-card bg-error-container p-4 text-body-md text-on-error-container"
      >
        {{ actionError }}
      </p>

      <section
        aria-labelledby="profile-settings-title"
        class="mt-6 rounded-card border border-border-subtle bg-surface p-6 shadow-paper sm:p-7"
      >
        <h3 id="profile-settings-title" class="text-headline-sm text-primary">Podaci</h3>
        <p class="mt-1 text-body-md text-secondary">
          Ažurirajte naziv i opis konfiguracijskog profila.
        </p>
        <form class="mt-6" @submit.prevent="saveProfile">
          <div class="grid gap-5">
            <AppInput
              id="profile-name"
              v-model.trim="profileForm.name"
              label="Naziv"
              required
              maxlength="255"
              :disabled="profileSaving"
            />
            <label for="profile-description" class="block text-label-md text-primary">
              Opis <span class="font-normal text-secondary">(opciono)</span>
              <textarea
                id="profile-description"
                v-model.trim="profileForm.description"
                :disabled="profileSaving"
                rows="4"
                class="mt-2 w-full resize-y rounded-control border border-border-subtle bg-surface-container-lowest px-4 py-3 text-body-md text-primary focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
              />
            </label>
          </div>
          <p v-if="profileError" role="alert" class="mt-5 text-body-md text-error">
            {{ profileError }}
          </p>
          <p v-if="profileSuccess" role="status" class="mt-5 text-body-md text-emerald-800">
            {{ profileSuccess }}
          </p>
          <div class="mt-7 flex justify-end">
            <button
              type="submit"
              :disabled="profileSaving || !profileForm.name"
              class="inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-wait disabled:opacity-60"
            >
              <span
                v-if="profileSaving"
                class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
              />
              {{ profileSaving ? 'Čuvanje…' : 'Sačuvaj izmjene' }}
            </button>
          </div>
        </form>
      </section>

      <section
        aria-labelledby="revisions-title"
        class="mt-6 rounded-card border border-border-subtle bg-surface p-6 shadow-paper sm:p-7"
      >
        <div class="mb-6">
          <h3 id="revisions-title" class="text-headline-sm text-primary">Revizije profila</h3>
          <p class="mt-1 text-body-md text-secondary">
            Pregledajte, izmijenite ili aktivirajte reviziju.
          </p>
        </div>
        <div v-if="revisions.length" class="divide-y divide-border-subtle">
          <article
            v-for="revision in revisions"
            :key="revision.id"
            role="button"
            tabindex="0"
            class="grid cursor-pointer gap-4 rounded-control px-3 py-5 hover:bg-interactive-hover focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary-container first:pt-3 last:pb-3 md:grid-cols-[minmax(0,1fr)_auto] md:items-center"
            @click="openRevision(revision)"
            @keydown.enter="openRevision(revision)"
            @keydown.space.prevent="openRevision(revision)"
          >
            <div class="flex min-w-0 gap-3">
              <span
                class="relative flex size-10 shrink-0 items-center justify-center rounded-control bg-surface-subtle text-secondary"
              >
                <AppIcon name="copy" class="size-6" />
              </span>
              <div class="min-w-0">
                <h4 class="truncate text-label-md text-primary">Revizija {{ revision.version }}</h4>
                <p class="mt-1 text-code-sm text-secondary">
                  {{ revision.created_by_username || 'Sistem' }},
                  {{ dateFormatter.format(new Date(revision.created_at)) }}
                </p>
              </div>
            </div>
            <div class="flex min-h-10 items-center justify-end gap-1 pr-4">
              <button
                v-if="canActivate(revision)"
                type="button"
                :aria-label="`Aktiviraj reviziju ${revision.version}`"
                title="Aktiviraj reviziju"
                class="inline-flex size-9 items-center justify-center rounded-control text-secondary hover:bg-white hover:text-primary focus:bg-white active:bg-white"
                @click.stop="openActivation(revision)"
              >
                <AppIcon name="check" class="size-[18px]" />
              </button>
              <span class="flex min-h-10 w-3 items-center justify-center">
                <span
                  :class="
                    revision.id === activeRevisionId ? 'bg-emerald-600' : 'bg-secondary-fixed-dim'
                  "
                  class="size-2 rounded-full"
                  :aria-label="revision.id === activeRevisionId ? 'Aktivna revizija' : undefined"
                  :title="revision.id === activeRevisionId ? 'Aktivna revizija' : undefined"
                />
              </span>
              <button
                type="button"
                :aria-label="
                  revision.id === activeRevisionId
                    ? `Pregledaj reviziju ${revision.version}`
                    : `Uredi reviziju ${revision.version}`
                "
                :title="revision.id === activeRevisionId ? 'Pregledaj reviziju' : 'Uredi reviziju'"
                class="inline-flex size-9 items-center justify-center rounded-control text-secondary hover:bg-surface-subtle hover:text-primary"
                @click.stop="openRevision(revision)"
              >
                <AppIcon name="arrow" class="size-[18px]" />
              </button>
            </div>
          </article>
        </div>
        <div
          v-else
          class="rounded-card border border-dashed border-border-prominent p-8 text-center"
        >
          <AppIcon name="copy" class="mx-auto size-7 text-secondary" />
          <p class="mt-3 text-label-md text-primary">Još nema revizija</p>
          <p class="mt-1 text-body-md text-secondary">Dodajte prvu reviziju ovog profila.</p>
        </div>
      </section>
    </template>

    <RevisionEditorDialog
      ref="draftDialog"
      v-model="draftForm"
      :revision="selectedRevision"
      :endpoints="endpoints"
      :embedding-models="embeddingModels"
      :reranker-models="rerankerModels"
      :llm-models="llmModels"
      :editable="formEditable"
      :saving="saving"
      :error="draftError"
      @save="saveDraft"
      @endpoint-change="loadModels"
    />
    <RevisionActivationDialog
      ref="activationDialog"
      :revision="selectedRevision"
      :impact="impact"
      :activating="activating"
      :error="activationError"
      @activate="activateSelectedRevision"
    />
  </div>
</template>
