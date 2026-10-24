import { computed, onMounted, ref, watch } from 'vue'
import { usePagination } from '../../../../../composables/usePagination'
import { errorMessage } from '../../../../../services/http'
import { listFeedback } from '../services/feedback'
import type { FeedbackListItem, FeedbackRating } from '../types'

type RatingFilter = 'all' | FeedbackRating

export const feedbackRatingOptions = [
  { value: 'all', label: 'Sve' },
  { value: 'like', label: 'Pozitivne' },
  { value: 'dislike', label: 'Negativne' },
] as const

function matchesSearch(item: FeedbackListItem, search: string): boolean {
  const query = search.trim().toLocaleLowerCase('sr-Latn')
  if (!query) return true
  return [item.question, item.username, item.functionality_name]
    .join(' ')
    .toLocaleLowerCase('sr-Latn')
    .includes(query)
}

export function useFeedbackList() {
  const feedback = ref<FeedbackListItem[]>([])
  const loading = ref(true)
  const loadError = ref('')
  const search = ref('')
  const rating = ref<RatingFilter>('all')
  const positiveFeedbackCount = computed(
    () => feedback.value.filter((item) => item.rating === 'like').length,
  )
  const negativeFeedbackCount = computed(
    () => feedback.value.filter((item) => item.rating === 'dislike').length,
  )
  const filteredFeedback = computed(() =>
    feedback.value.filter((item) => {
      if (rating.value !== 'all' && item.rating !== rating.value) return false
      return matchesSearch(item, search.value)
    }),
  )
  const pagination = usePagination(filteredFeedback)
  watch([search, rating], pagination.resetPage)

  async function load() {
    loading.value = true
    loadError.value = ''
    try {
      feedback.value = await listFeedback()
    } catch (error) {
      loadError.value = errorMessage(error)
    } finally {
      loading.value = false
    }
  }

  onMounted(load)

  return {
    feedback,
    loading,
    loadError,
    search,
    rating,
    positiveFeedbackCount,
    negativeFeedbackCount,
    filteredFeedback,
    pagination,
    load,
  }
}
