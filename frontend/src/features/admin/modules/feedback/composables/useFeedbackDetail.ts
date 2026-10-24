import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { errorMessage } from '../../../../../services/http'
import { getFeedback } from '../services/feedback'
import type { FeedbackDetail } from '../types'

export function useFeedbackDetail() {
  const route = useRoute()
  const feedbackId = computed(() => Number(route.params.feedbackId))
  const feedback = ref<FeedbackDetail | null>(null)
  const loading = ref(true)
  const loadError = ref('')
  const sourceSummary = computed(() => {
    const sources = feedback.value?.sources ?? []
    const rerankingUsed = sources.some((source) => source.rerank_score !== null)
    return {
      retrieved: sources.length,
      reranked: rerankingUsed
        ? sources.filter(
            (source) =>
              source.selection_status === 'used' ||
              source.selection_status === 'outside_score_margin',
          ).length
        : null,
      used: sources.filter((source) => source.selection_status === 'used').length,
    }
  })

  async function load() {
    loading.value = true
    loadError.value = ''
    try {
      feedback.value = await getFeedback(feedbackId.value)
    } catch (error) {
      loadError.value = errorMessage(error)
    } finally {
      loading.value = false
    }
  }

  watch(feedbackId, load)
  onMounted(load)

  return { feedback, loading, loadError, sourceSummary, load }
}
