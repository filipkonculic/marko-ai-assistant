<script setup lang="ts">
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AdminLoadingState from '../../../components/AdminLoadingState.vue'
import DocumentForm from '../components/DocumentForm.vue'
import DocumentVersionList from '../components/DocumentVersionList.vue'
import { useDocumentDetail } from '../composables/useDocumentDetail'

const {
  functionalityCode,
  document,
  groups,
  versions,
  form,
  selectedFile,
  loading,
  saving,
  uploading,
  activatingId,
  loadError,
  formError,
  formSuccess,
  versionError,
  load,
  save,
  chooseFile,
  upload,
  activateVersion,
} = useDocumentDetail()
</script>

<template>
  <div>
    <RouterLink
      :to="
        functionalityCode
          ? { name: 'admin-functionality-knowledge', params: { functionalityCode } }
          : { name: 'admin-documents' }
      "
      class="inline-flex min-h-10 items-center gap-2 text-label-md text-secondary hover:text-primary"
    >
      <AppIcon name="arrow-left" class="size-[18px]" />
      Svi dokumenti
    </RouterLink>

    <AdminLoadingState v-if="loading" label="Učitavanje dokumenta…" />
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
    <template v-else-if="document">
      <header class="mt-4 border-b border-border-subtle pb-7">
        <div class="flex flex-wrap items-center gap-3">
          <p class="text-code-sm tracking-wide text-secondary uppercase">
            Dokument #{{ document.id }}
          </p>
          <span
            :class="document.is_active ? 'bg-emerald-600' : 'bg-secondary-fixed-dim'"
            class="size-2 rounded-full"
            :aria-label="document.is_active ? 'Aktivan dokument' : 'Neaktivan dokument'"
            :title="document.is_active ? 'Aktivan dokument' : 'Neaktivan dokument'"
          />
        </div>
        <h1 class="mt-2 font-editorial text-headline-lg text-primary">{{ document.title }}</h1>
        <p class="mt-2 max-w-reading text-body-md text-secondary">
          Uredite pristup dokumentu i upravljajte verzijama.
        </p>
      </header>

      <div class="mt-7 grid items-start gap-6 xl:grid-cols-[minmax(0,5fr)_minmax(22rem,3fr)]">
        <section
          aria-labelledby="document-settings-title"
          class="rounded-card border border-border-subtle bg-surface p-6 shadow-paper sm:p-7"
        >
          <h2 id="document-settings-title" class="text-headline-sm text-primary">
            Podaci i pristup
          </h2>
          <p class="mt-1 text-body-md text-secondary">
            Ove postavke se primjenjuju na sve verzije dokumenta.
          </p>
          <form class="mt-6" @submit.prevent="save">
            <DocumentForm
              v-model="form"
              :groups="groups"
              :disabled="saving"
              id-prefix="edit-document"
            />
            <p v-if="formError" role="alert" class="mt-5 text-body-md text-error">
              {{ formError }}
            </p>
            <p v-if="formSuccess" role="status" class="mt-5 text-body-md text-emerald-800">
              {{ formSuccess }}
            </p>
            <div class="mt-7 flex justify-end">
              <button
                type="submit"
                :disabled="saving || !form.title"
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

        <section
          aria-labelledby="upload-title"
          class="rounded-card border border-border-subtle bg-surface p-6 shadow-paper sm:p-7"
        >
          <h2 id="upload-title" class="text-headline-sm text-primary">Nova verzija</h2>
          <p class="mt-1 text-body-md text-secondary">
            Prva verzija automatski postaje aktivna. Naredne verzije aktivirate ručno.
          </p>
          <label
            class="mt-6 flex cursor-pointer flex-col items-center rounded-card border-2 border-dashed border-border-prominent bg-surface-subtle p-7 text-center hover:bg-interactive-hover"
          >
            <AppIcon name="upload" class="size-7 text-secondary" />
            <span
              class="mt-3 max-w-full text-label-md text-primary [overflow-wrap:anywhere]"
              :title="selectedFile?.name"
            >
              {{ selectedFile?.name ?? 'Izaberite fajl' }}
            </span>
            <span class="mt-1 text-code-sm text-secondary">Podržan je format .docx</span>
            <input
              ref="fileInput"
              type="file"
              accept=".docx,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
              class="sr-only"
              :disabled="uploading"
              @change="chooseFile"
            />
          </label>
          <button
            type="button"
            :disabled="!selectedFile || uploading"
            class="mt-4 inline-flex min-h-11 w-full items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-wait disabled:opacity-60"
            @click="upload"
          >
            <span
              v-if="uploading"
              class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
            />
            {{ uploading ? 'Slanje…' : 'Dodaj verziju' }}
          </button>
        </section>
      </div>

      <section
        aria-labelledby="versions-title"
        class="mt-6 rounded-card border border-border-subtle bg-surface p-6 shadow-paper sm:p-7"
      >
        <div class="mb-6">
          <h2 id="versions-title" class="text-headline-sm text-primary">Verzije dokumenta</h2>
          <p class="mt-1 text-body-md text-secondary">Aktivirajte neaktivnu verziju.</p>
        </div>
        <p
          v-if="versionError"
          role="alert"
          class="mb-5 rounded-control bg-error-container p-4 text-body-md text-on-error-container"
        >
          {{ versionError }}
        </p>
        <DocumentVersionList
          :versions="versions"
          :activating-id="activatingId"
          @activate="activateVersion"
        />
      </section>
    </template>
  </div>
</template>
