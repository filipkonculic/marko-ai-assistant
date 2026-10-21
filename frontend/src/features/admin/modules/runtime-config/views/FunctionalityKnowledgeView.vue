<script setup lang="ts">
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import FunctionalityDocumentTable from '../components/FunctionalityDocumentTable.vue'
import KnowledgeImportDialog from '../components/KnowledgeImportDialog.vue'
import KnowledgeRemoveDialog from '../components/KnowledgeRemoveDialog.vue'
import { useFunctionalityKnowledge } from '../composables/useFunctionalityKnowledge'
import type { Functionality } from '../types'

const props = defineProps<{ functionality: Functionality }>()
const {
  memberships,
  loading,
  loadError,
  availableDocuments,
  importing,
  importError,
  removing,
  removeError,
  documentsPendingRemoval,
  knowledgeConfigured,
  load,
  openImportDialog,
  importDocuments,
  openRemoveDialog,
  removeDocuments,
} = useFunctionalityKnowledge(props)
</script>

<template>
  <section class="mt-7">
    <div
      v-if="!knowledgeConfigured"
      class="mb-6 rounded-card bg-secondary-container p-5 text-body-md text-primary"
    >
      Aktivirajte konfiguraciju funkcionalnosti prije upravljanja dokumentima baze znanja.
    </div>
    <div class="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
      <div>
        <h2 class="font-editorial text-headline-lg text-primary">Baza znanja</h2>
        <p class="mt-2 max-w-reading text-body-md text-secondary">
          Upravljajte dokumentima koji čine bazu znanja funkcionalnosti.
        </p>
      </div>
      <button
        type="button"
        :disabled="!knowledgeConfigured || removing"
        class="inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-not-allowed disabled:opacity-60"
        @click="openImportDialog"
      >
        <AppIcon name="import" class="size-[18px]" /> Uvezi dokumente
      </button>
    </div>

    <FunctionalityDocumentTable
      :memberships="memberships"
      :functionality-code="functionality.code"
      :loading="loading"
      :load-error="loadError"
      :knowledge-configured="knowledgeConfigured"
      :removing="removing"
      @retry="load"
      @remove="openRemoveDialog"
    />
    <KnowledgeImportDialog
      ref="importDialog"
      :documents="availableDocuments"
      :importing="importing"
      :error="importError"
      @import="importDocuments"
    />
    <KnowledgeRemoveDialog
      ref="removeDialog"
      :documents="documentsPendingRemoval"
      :removing="removing"
      :error="removeError"
      @remove="removeDocuments"
    />
  </section>
</template>
