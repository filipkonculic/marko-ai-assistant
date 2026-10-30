import { computed, nextTick, onMounted, ref, useTemplateRef, watch } from 'vue'
import { useRoute } from 'vue-router'
import { errorMessage } from '../../../../../services/http'
import RevisionActivationDialog from '../components/RevisionActivationDialog.vue'
import RevisionEditorDialog from '../components/RevisionEditorDialog.vue'
import { createRevisionPayload } from '../revisionPayload'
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

export function useConfigurationProfileDetail() {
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
  const draftDialog = useTemplateRef<InstanceType<typeof RevisionEditorDialog>>('draftDialog')
  const activationDialog =
    useTemplateRef<InstanceType<typeof RevisionActivationDialog>>('activationDialog')
  const draftForm = ref<RevisionPayload | null>(null)
  const formEditable = ref(false)
  const isActiveProfile = computed(
    () => profile.value?.id === functionality.value?.active_profile_id,
  )
  const isArchived = computed(() => profile.value?.is_active === false)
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

  async function load() {
    loading.value = true
    loadError.value = ''
    let linkedRevision: ConfigurationRevision | undefined
    try {
      const functionalityValue = await getFunctionality(functionalityCode.value)
      functionality.value = functionalityValue
      const [profileValue, revisionValues, endpointValues, embeddingValues, rerankerValues] =
        await Promise.all([
          getProfile(profileId.value),
          listRevisions(profileId.value),
          listLlmEndpoints(),
          functionalityValue.uses_knowledge_base ? listEmbeddingModels() : Promise.resolve([]),
          functionalityValue.uses_knowledge_base ? listRerankerModels() : Promise.resolve([]),
        ])
      if (profileValue.functionality_code !== functionalityCode.value) {
        throw new Error('Konfiguracijski profil ne pripada odabranoj funkcionalnosti.')
      }
      profile.value = profileValue
      profileForm.value = {
        name: profile.value.name,
        description: profile.value.description,
      }
      revisions.value = revisionValues
      const linkedRevisionId = Number(route.query.revision)
      linkedRevision = revisions.value.find((revision) => revision.id === linkedRevisionId)
      endpoints.value = endpointValues
      embeddingModels.value = embeddingValues
      rerankerModels.value = rerankerValues
    } catch (error) {
      loadError.value = error instanceof Error ? error.message : errorMessage(error)
    } finally {
      loading.value = false
    }
    if (linkedRevision) {
      await nextTick()
      openRevision(linkedRevision)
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
    if (!profile.value?.is_active || !profileForm.value.name || profileSaving.value) return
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
    draftForm.value = createRevisionPayload(revision)
    draftDialog.value?.showModal()
  }

  async function openDraft(source?: ConfigurationRevision | null) {
    if (!profile.value?.is_active) return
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
    draftForm.value = createRevisionPayload(base)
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
    return profile.value?.is_active === true && ['draft', 'archived'].includes(revision.status)
  }

  function openRevision(revision: ConfigurationRevision) {
    if (profile.value?.is_active && revision.status === 'draft') void openDraft(revision)
    else void openPreview(revision)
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

  return {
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
  }
}
