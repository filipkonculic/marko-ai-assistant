import { computed, onMounted, ref, useTemplateRef, watch } from 'vue'
import AppDeleteDialog from '../../../../../components/ui/AppDeleteDialog.vue'
import { usePagination } from '../../../../../composables/usePagination'
import { errorMessage } from '../../../../../services/http'
import { createProfile, deleteProfile, listProfiles } from '../services/runtimeConfig'
import type { ConfigurationProfile, Functionality } from '../types'

export function useConfiguration(props: Readonly<{ functionality: Functionality }>) {
  const profiles = ref<ConfigurationProfile[]>([])
  const loading = ref(true)
  const loadError = ref('')
  const search = ref('')
  const createDialog = useTemplateRef<HTMLDialogElement>('createDialog')
  const deleteDialog = useTemplateRef<InstanceType<typeof AppDeleteDialog>>('deleteDialog')
  const selectedProfile = ref<ConfigurationProfile | null>(null)
  const deleting = ref(false)
  const deleteError = ref('')
  const name = ref('')
  const description = ref('')
  const saving = ref(false)
  const saveError = ref('')

  const orderedProfiles = computed(() =>
    [...profiles.value].sort(
      (first, second) =>
        Number(second.id === props.functionality.active_profile_id) -
        Number(first.id === props.functionality.active_profile_id),
    ),
  )
  const filteredProfiles = computed(() => {
    const query = search.value.trim().toLocaleLowerCase('bs')
    if (!query) return orderedProfiles.value
    return orderedProfiles.value.filter(
      (profile) =>
        profile.name.toLocaleLowerCase('bs').includes(query) ||
        profile.description.toLocaleLowerCase('bs').includes(query),
    )
  })
  const pagination = usePagination(filteredProfiles)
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
    try {
      profiles.value = await listProfiles(props.functionality.code)
    } catch (error) {
      loadError.value = errorMessage(error)
    } finally {
      loading.value = false
    }
  }

  function openCreateDialog() {
    name.value = ''
    description.value = ''
    saveError.value = ''
    createDialog.value?.showModal()
  }

  function closeCreateDialog() {
    if (!saving.value) createDialog.value?.close()
  }

  function openDeleteDialog(profile: ConfigurationProfile) {
    if (profile.id === props.functionality.active_profile_id) return
    selectedProfile.value = profile
    deleteError.value = ''
    deleteDialog.value?.showModal()
  }

  function closeDeleteDialog() {
    if (deleting.value) return
    deleteDialog.value?.close()
    selectedProfile.value = null
    deleteError.value = ''
  }

  async function remove() {
    if (!selectedProfile.value || deleting.value) return
    deleting.value = true
    deleteError.value = ''
    try {
      const profileId = selectedProfile.value.id
      await deleteProfile(profileId)
      profiles.value = profiles.value.filter((profile) => profile.id !== profileId)
      deleteDialog.value?.close()
      selectedProfile.value = null
    } catch (error) {
      deleteError.value = errorMessage(error)
    } finally {
      deleting.value = false
    }
  }

  async function create() {
    if (!name.value.trim() || saving.value) return
    saving.value = true
    saveError.value = ''
    try {
      const profile = await createProfile(
        props.functionality.code,
        name.value.trim(),
        description.value.trim(),
      )
      profiles.value.push(profile)
      createDialog.value?.close()
    } catch (error) {
      saveError.value = errorMessage(error)
    } finally {
      saving.value = false
    }
  }

  watch(search, pagination.resetPage)
  watch(
    () => props.functionality.code,
    () => {
      pagination.resetPage()
      void load()
    },
  )
  onMounted(load)

  return {
    profiles,
    loading,
    loadError,
    search,
    name,
    description,
    saving,
    saveError,
    selectedProfile,
    deleting,
    deleteError,
    filteredProfiles,
    pagination,
    dateFormatter,
    load,
    openCreateDialog,
    closeCreateDialog,
    openDeleteDialog,
    closeDeleteDialog,
    remove,
    create,
  }
}
