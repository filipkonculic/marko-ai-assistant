import { computed, onMounted, ref } from 'vue'
import { errorMessage } from '../../../../../services/http'
import {
  checkCalendarAccount,
  getCalendarAccount,
  saveCalendarAccount,
} from '../services/calendarAccount'
import type {
  CalendarCandidate,
  NextcloudCalendarAccount,
  NextcloudCalendarAccountPayload,
} from '../types'

function emptyForm(): NextcloudCalendarAccountPayload {
  return {
    username: '',
    calendar_url: '',
    calendar_display_name: '',
  }
}

function accountForm(account: NextcloudCalendarAccount): NextcloudCalendarAccountPayload {
  return {
    username: account.username,
    calendar_url: account.calendar_url,
    calendar_display_name: account.calendar_display_name,
  }
}

export function useCalendarAccount(userId: number) {
  const account = ref<NextcloudCalendarAccount | null>(null)
  const form = ref<NextcloudCalendarAccountPayload>(emptyForm())
  const appPassword = ref('')
  const calendars = ref<CalendarCandidate[]>([])
  const loading = ref(true)
  const saving = ref(false)
  const checking = ref(false)
  const error = ref('')
  const success = ref('')
  const calendarOptions = computed(() => {
    const options = [...calendars.value]
    if (
      form.value.calendar_url &&
      !options.some((candidate) => candidate.url === form.value.calendar_url)
    ) {
      options.unshift({
        url: form.value.calendar_url,
        display_name: form.value.calendar_display_name || form.value.calendar_url,
      })
    }
    return options
  })

  async function load() {
    loading.value = true
    error.value = ''
    try {
      account.value = await getCalendarAccount(userId)
      form.value = account.value ? accountForm(account.value) : emptyForm()
    } catch (reason) {
      error.value = errorMessage(reason)
    } finally {
      loading.value = false
    }
  }

  async function save() {
    if (!form.value.username || saving.value) return
    saving.value = true
    error.value = ''
    success.value = ''
    try {
      const payload = { ...form.value }
      if (appPassword.value) payload.app_password = appPassword.value
      account.value = await saveCalendarAccount(userId, payload)
      form.value = accountForm(account.value)
      appPassword.value = ''
      success.value = 'Nextcloud nalog je sačuvan.'
    } catch (reason) {
      error.value = errorMessage(reason)
    } finally {
      saving.value = false
    }
  }

  async function check() {
    if (
      !form.value.username ||
      (!account.value?.has_app_password && !appPassword.value) ||
      checking.value
    )
      return
    checking.value = true
    error.value = ''
    success.value = ''
    try {
      const result = await checkCalendarAccount(userId, {
        username: form.value.username,
        ...(appPassword.value ? { app_password: appPassword.value } : {}),
      })
      calendars.value = result.calendars
      if (result.calendars.length === 1) selectCalendar(result.calendars[0].url)
    } catch (reason) {
      calendars.value = []
      form.value.calendar_url = ''
      form.value.calendar_display_name = ''
      error.value = errorMessage(reason)
    } finally {
      checking.value = false
    }
  }

  function selectCalendar(url: string) {
    const calendar = calendarOptions.value.find((candidate) => candidate.url === url)
    form.value.calendar_url = url
    form.value.calendar_display_name = calendar?.display_name ?? ''
  }

  onMounted(load)
  return {
    account,
    form,
    appPassword,
    calendars,
    calendarOptions,
    loading,
    saving,
    checking,
    error,
    success,
    save,
    check,
    selectCalendar,
  }
}
