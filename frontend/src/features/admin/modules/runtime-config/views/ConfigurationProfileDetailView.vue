<script setup lang="ts">
import { computed } from 'vue'
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AppInput from '../../../../../components/ui/AppInput.vue'
import AppPagination from '../../../../../components/ui/AppPagination.vue'
import { usePagination } from '../../../../../composables/usePagination'
import AdminLoadingState from '../../../components/AdminLoadingState.vue'
import RevisionActivationDialog from '../components/RevisionActivationDialog.vue'
import RevisionEditorDialog from '../components/RevisionEditorDialog.vue'
import { useConfigurationProfileDetail } from '../composables/useConfigurationProfileDetail'

const {
  functionalityCode,
  functionality,
  profile,
  profileForm,
  revisions,
  endpoints,
  embeddingModels,
  rerankerModels,
  llmModels,
  loading,
  loadError,
  profileSaving,
  profileError,
  profileSuccess,
  actionMessage,
  actionError,
  draftError,
  activationError,
  saving,
  activating,
  impact,
  selectedRevision,
  draftForm,
  formEditable,
  isActiveProfile,
  isArchived,
  activeRevisionId,
  existingDraft,
  dateFormatter,
  load,
  saveProfile,
  openDraft,
  saveDraft,
  openActivation,
  canActivate,
  openRevision,
  activateSelectedRevision,
  loadModels,
} = useConfigurationProfileDetail()
const revisionItems = computed(() => revisions.value)
const revisionPagination = usePagination(revisionItems)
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
            <span
              v-if="isArchived"
              role="img"
              aria-label="Arhivirano"
              title="Arhivirano"
              class="inline-flex text-secondary"
            >
              <AppIcon name="archive" class="size-4" />
            </span>
            <p class="text-code-sm tracking-wide text-secondary uppercase">
              Konfiguracijski profil #{{ profile.id }}
            </p>
            <span
              v-if="!isArchived"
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
          v-if="!isArchived"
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
              :disabled="profileSaving || isArchived"
            />
            <label for="profile-description" class="block text-label-md text-primary">
              Opis <span class="font-normal text-secondary">(opciono)</span>
              <textarea
                id="profile-description"
                v-model.trim="profileForm.description"
                :disabled="profileSaving || isArchived"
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
          <div v-if="!isArchived" class="mt-7 flex justify-end">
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
        <div
          v-if="revisions.length"
          class="overflow-hidden rounded-card border border-border-subtle"
        >
          <div class="divide-y divide-border-subtle">
            <article
              v-for="revision in revisionPagination.paginatedItems.value"
              :key="revision.id"
              role="button"
              tabindex="0"
              class="grid cursor-pointer gap-4 px-5 py-5 hover:bg-interactive-hover focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary-container md:grid-cols-[minmax(0,1fr)_auto] md:items-center"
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
                  <h4 class="truncate text-label-md text-primary">
                    Revizija {{ revision.version }}
                  </h4>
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
                    isArchived || revision.id === activeRevisionId
                      ? `Pregledaj reviziju ${revision.version}`
                      : `Uredi reviziju ${revision.version}`
                  "
                  :title="
                    isArchived || revision.id === activeRevisionId
                      ? 'Pregledaj reviziju'
                      : 'Uredi reviziju'
                  "
                  class="inline-flex size-9 items-center justify-center rounded-control text-secondary hover:bg-surface-subtle hover:text-primary"
                  @click.stop="openRevision(revision)"
                >
                  <AppIcon name="arrow" class="size-[18px]" />
                </button>
              </div>
            </article>
          </div>
          <AppPagination
            v-model:page="revisionPagination.page.value"
            :page-count="revisionPagination.pageCount.value"
            :range-start="revisionPagination.rangeStart.value"
            :range-end="revisionPagination.rangeEnd.value"
            :total="revisionPagination.total.value"
          />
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
      :uses-knowledge-base="functionality?.uses_knowledge_base ?? false"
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
      :uses-knowledge-base="functionality?.uses_knowledge_base ?? false"
      @activate="activateSelectedRevision"
    />
  </div>
</template>
